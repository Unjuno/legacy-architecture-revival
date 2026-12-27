"""Compare full and truncated compilation after matched active acquisition."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
from r240 import callback, clock, library, m, other, panel, query, scan
from r245 import predictions
from r247 import costs, select
from r248 import pack


def construct(key,pool,loss,cap,*,probe_count=256):
    if probe_count<=0:
        raise ValueError("positive probe count required")
    start = clock()
    ids = loss.argsort(kind='stable')[:cap]
    ids = ids[loss[ids]<=loss[ids[0]]+12]
    tables = np.ascontiguousarray(pool[ids,1:])
    levels = loss[ids]
    weights = 19**(levels[-1]-levels)
    bank = pack(tables,weights)
    mid = clock()
    k = 0
    if len(bank)>13:
        probes = random.Random(key+400000000).choices([0,1],k=probe_count*70)
        votes = predictions(tables,np.array(probes,np.uint8).reshape(probe_count,70))
        k = int(costs(votes,weights)[1].argmin())
    compiled = tables[k].tobytes()
    return mid-start,clock()-mid,bank,compiled,tables,levels,k


def build(lib,r,ref):
    key,gold = r['key'],r['gold']
    assert key==ref['key']
    start = clock()
    rng = random.Random(key)
    noise = [int(rng.random()<.05) for _ in range(48)]
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^z] for q,z in zip(qs,noise)]
    pool = scan(lib,trace)

    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^noise[40+j]

    loss,b = query(lib,'B',key,pool,answer)
    pool[:,0] = loss
    gate = int((loss==loss.min()).sum())>1
    if gate:
        loss,a = query(lib,'A',key,pool,lambda q,j:answer(q,j+4))
    shared = clock()-start
    assert trace==r['trace'] and b['trace']==r['B']['trace'] and gate==r['gate']
    assert not gate or a['trace']==r['A']['trace']
    order = (16,1024) if key%2 else (1024,16)
    outputs = {n:construct(key,pool,loss,n) for n in order}
    row = dict(key=key,truth=ref['truth'],model=dict(ref['model']),labels=dict(ref['labels']),
               direct_exact=ref['direct_exact'],compiled_exact=ref['compiled_exact'],shared_ns=shared)
    for n,label,student in [(16,'j','w'),(1024,'J','c')]:
        prep,compile_ns,bank,table,tables,levels,k = outputs[n]
        _,checks = select(lib,key,tables,levels)
        assert k==checks[n][1]
        row[label+'_ns'],row[student+'_ns'] = prep,compile_ns
        if n==1024:
            assert bank.hex()==ref['model']['J'] and table.hex()==ref['model']['c']
        else:
            row['model']['j'] = bank.hex()
            row['model']['w'] = table.hex()
            raw = bytes(random.Random(key+500000000).choices(b'ab',k=4480))
            row['labels']['w'] = bytes(m.accepts(table[:10],table[10],raw[i:i+70].decode())
                                       for i in range(0,4480,70)).hex()
            row['narrow_exact'] = m.equivalent((table[:10],table[10]),gold)
    return row


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    start = clock()
    lib = library(sys.argv[2])
    setup = clock()-start
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.costs247.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_char_p,ct.c_void_p]
    lib.costs247.restype = None
    with open('results/r249/tasks/runs.jsonl') as tasks, open('results/r249/inputs.jsonl') as refs, (root/'inputs.jsonl').open('x') as f:
        for r,ref in zip(map(json.loads,tasks),map(json.loads,refs),strict=True):
            print(json.dumps(build(lib,r,ref)),file=f,flush=True)
            assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(dict(cpu=m.cpu_model_name(),numpy=np.__version__,
        python=sys.version,setup_ns=setup,cpu_s=time.process_time()),indent=2))
