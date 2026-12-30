"""Late widening after native narrow acquisition."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r317 import EXTRA,clock,exclusions,five_targets,m,panel,prepare,words,predictions
from r325 import Answer,native
from r323 import scan
from r326 import other
from r329 import score,endpoints


def acquire(lib,key,gold):
    start = clock()
    qs = panel+random.Random(key+1000000).sample(other,16)
    rng = random.Random(key)
    def ask(q):
        return m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)
    trace = [[q,ask(q)] for q in qs[:36]]
    pool = scan(lib,trace)
    n = int((pool[:,0]<=int(pool[0,0])+1).sum())
    raw = native(lib,key,pool[:n],trace,ask)
    built = clock()
    loss = sum(m.accepts(raw[:10],raw[-1],m.WORDS[q])!=y for q,y in trace)
    expand = n<len(pool) and loss>int(pool[n,0])
    return pool,raw,dict(key=key,n=n,trace=trace,loss=loss,expand=expand,
                         common=built-start,trigger=clock()-built)


def widen(pool,trace):
    q,y = np.array(trace[36:]).T
    bits = np.array([[int(m.WORDS[i][j]=='b') if j<len(m.WORDS[i]) else -1
                      for i in q] for j in range(8)])
    h = endpoints(pool[:,1:11],bits,y)
    votes = (pool[:,11,None]>>h)&1
    loss = pool[:,0]+(votes!=y).sum(1)
    return bytes(pool[loss.argmin(),1:])


def batch(lib,group):
    inputs = [acquire(lib,r['key'],r['gold']) for r in group]
    tick = clock()
    count = sum(row['expand'] for _,_,row in inputs)
    picked = set(random.Random(group[0]['key']+335000000).sample(range(32),count))
    cost = clock()-tick
    for j,(r,(pool,raw,row)) in enumerate(zip(group,inputs)):
        key,gold = r['key'],r['gold']
        assert row['trace']==r['N']['trace'] and raw.hex()==r['N']['model']
        assert pool[:row['n']].tobytes().hex()==r['bank']
        row.update(pool=pool.tobytes().hex(),picked=j in picked,sample=cost/32)
        test = words(key,900000000)
        truth = bytes(m.accepts(*gold,w) for w in test)
        for a in random.Random(key).sample('NWTR',4):
            start = clock()
            wide = a=='W' or (a=='T' and row['expand']) or (a=='R' and row['picked'])
            t = widen(pool,row['trace']) if wide else raw
            assert len(t)==11 and max(t[:10])<5 and 0<t[10]<31
            model = t[:10],t[10]
            built = clock()
            labels = bytes(m.accepts(*model,w) for w in test)
            elapsed = clock()-built
            row[a] = dict(model=t.hex(),labels=labels.hex(),select=built-start,
                          execute=elapsed,correct=sum(x==y for x,y in zip(labels,truth)),
                          exact=bool(m.equivalent(model,gold)))
        assert row['W']['model']==row['T']['model']
        yield row


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode323.argtypes = [ct.c_int]+[ct.c_void_p]*3
    lib.acquire325.argtypes = [ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,Answer]
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with open('results/r334/tasks.jsonl') as f,(root/'tasks.jsonl').open('x') as dst:
        for _ in range(48):
            group = [json.loads(next(f)) for _ in range(32)]
            for row in batch(lib,group):
                print(json.dumps(row),file=dst)
            assert time.process_time()<240
        assert not f.read()
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
