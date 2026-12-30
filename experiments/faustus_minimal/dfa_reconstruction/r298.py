"""Fresh weighted acquisition with bank-by-transcript interventions."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r294 import beam, clock, encode, exclusions, expit, five_targets, m, other, panel, scan
from r297 import extract, query, words


def build(lib,arm,trace,prior,weights):
    if arm=='C':
        ranked = scan(lib,trace)
        loss = ranked[:,0]-ranked[0,0]
        return ranked[loss<=1,1:].copy(),int(sum(loss==0)),bool(loss[-1]<=1)
    p = prior
    if arm=='L':
        w,v,b,c = weights
        p = expit(np.maximum(encode(trace)@w+b,0)@v+c)
    pool,_ = beam(trace,p,lib.bound294,True)
    body,n,_ = extract(pool.tobytes().hex(),trace)
    return body,n,False


def task(lib,key,gold,weights,prior):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    rng = random.Random(key+620000000)
    flips = [int(rng.random()<.05) for _ in range(8)]

    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^flips[j]

    shared = clock()-start
    data = {}
    for a in random.Random(key).sample('CEL',3):
        start = clock()
        body,n,saturated = build(lib,a,trace,prior,weights)
        ready = clock()
        result = query(body,n,trace,key,'W',answer,None)
        raw = bytes(body[result['steps'][-1]['index']])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
        end = clock()
        data[a] = dict(body=body.tobytes().hex(),n=n,saturated=saturated,
                       build=ready-start,query=end-ready,steps=result['steps'])
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    for a,bank in data.items():
        body = np.frombuffer(bytes.fromhex(bank['body']),np.uint8).reshape(-1,11)
        bank['covered'] = bool((body==list(gold[0])+[gold[1]]).all(1).any())
        bank['replay'] = {}
        for b,policy in data.items():
            loss = (np.arange(len(body))>=bank['n']).astype(int)
            for step in policy['steps']:
                q,y = step['q'],step['y']
                loss += [m.accepts(t[:10],t[10],m.WORDS[q])!=y for t in map(bytes,body)]
            idx = int(loss.argmin())
            assert a!=b or idx==policy['steps'][-1]['index']
            raw = bytes(body[idx])
            model = raw[:10],raw[10]
            labels = bytes(m.accepts(*model,x) for x in test)
            bank['replay'][b] = dict(index=idx,exact=bool(m.equivalent(model,gold)),
                                      correct=sum(x==y for x,y in zip(labels,truth)),labels=labels.hex())
    return dict(key=key,gold=gold,trace=trace,shared=shared,data=data,truth=truth.hex())
def main(root,search):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in ('r286/B/inputs','r291/tasks','r292/tasks','r293/tasks','r294/tasks','r282_retry/runs','r285/inputs'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    start = clock()
    with np.load('results/r181/train.npz') as f:
        prior = f['y'].mean(0)
    meta = dict(prior_ns=clock()-start,cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,
                numpy=np.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),fits={})
    start = clock()
    lib = ct.CDLL(search)
    lib.bound294.argtypes = [ct.c_int]*3+[ct.c_void_p]*3
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    assert lib.build223(1)==84723248
    meta['catalogue_ns'] = clock()-start
    with (root/'tasks.jsonl').open('x') as dst:
        for seed in range(29801,29804):
            start = clock()
            with np.load(f'results/r181/{seed-11700}.npz') as f:
                weights = tuple(f[f'arr_{j}'] for j in range(4))
            meta['fits'][seed] = clock()-start
            stream = five_targets(seed,seen)
            for i in range(128):
                print(json.dumps(task(lib,seed*1000+i,next(stream),weights,prior)),file=dst)
                assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
