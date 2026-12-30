"""Replay the same observations against nested pre-update shortlists."""
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
from r228 import library, m, scan
from r245 import caps
from r250 import construct

sys.path.insert(0,'scripts')
from r251_exact import count

clock = time.perf_counter_ns


def update(pool,trace):
    loss = pool[:,0].astype(int)
    ids = np.arange(len(pool))
    for q,y in trace:
        state = np.zeros(len(pool),int)
        for b in bin(q+1)[3:]:
            state = pool[ids,1+2*state+int(b)]
        loss += ((pool[:,11]>>state)&1)!=y
    return loss


def compile_prefix(key,pool,trace):
    start = clock()
    loss = update(pool,trace)
    bank_ns,compile_ns,bank,compiled,tables,levels,k = construct(key,pool,loss,16)
    total = clock()-start
    ids = loss.argsort(kind='stable')[:len(tables)]
    assert np.array_equal(tables,pool[ids,1:])
    return dict(ids=ids.tolist(),loss=levels.tolist(),choice=k,bank=bank.hex(),
                table=compiled.hex(),total_ns=total,bank_ns=bank_ns,compile_ns=compile_ns)


def task(lib,r,ref):
    key = r['key']
    assert key==ref['key'] and r['gate']
    start = clock()
    pool = scan(lib,r['trace'])
    loss = update(pool,r['B']['trace']+r['A']['trace'])
    pool[:,0] = loss
    pool = pool[loss.argsort(kind='stable')]
    rec = dict(key=key,reconstruct_ns=clock()-start,active={},uniform={})
    cells = [(p,n) for p in ('active','uniform') for n in caps]
    for p,n in random.Random(key).sample(cells,len(cells)):
        rec[p][n] = compile_prefix(key,pool[:n],ref[p]['trace'])
    target = bytes(r['gold'][0]+[r['gold'][1]])
    rank = next((i for i,t in enumerate(pool[:,1:]) if t.tobytes()==target),None)
    rec['target_index'] = rank
    for p in ('active','uniform'):
        for n,arm in rec[p].items():
            table = bytes.fromhex(arm['table'])
            arm.update(hits=count(table,target,70),exact=table==target,included=rank in arm['ids'])
            if n==16:
                assert arm['table']==ref[p]['model']['w'] and arm['hits']==ref[p]['hits']
                assert arm['bank']==ref[p]['model']['j']
    return rec


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    start = clock()
    lib = library(sys.argv[2])
    setup = clock()-start
    tasks = {r['key']:r for r in map(json.loads,open('results/r249/tasks/runs.jsonl'))}
    with open('results/r252/runs.jsonl') as source, (root/'runs.jsonl').open('x') as out:
        for ref in map(json.loads,source):
            print(json.dumps(task(lib,tasks[ref['key']],ref)),file=out,flush=True)
            assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(dict(cpu=m.cpu_model_name(),python=sys.version,
        numpy=np.__version__,setup_ns=setup,cpu_s=time.process_time()),indent=2))
