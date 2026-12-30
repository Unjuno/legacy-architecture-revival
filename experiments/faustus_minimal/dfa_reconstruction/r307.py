"""One fresh worker per method and fit. Only the oracle and evaluator see gold."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import resource
import sys
import time
import numpy as np
from r181 import draw
from r298 import build, clock, encode, expit, m, other, panel, query, words


def solve(a, lib, prior, weights, key, trace, answer):
    if a == 'D':
        qs = sorted(set(range(511)) - {q for q,_ in trace})
        extra = random.Random(key+610000000).sample(qs,8)
        steps = [dict(q=q,y=answer(q,j)) for j,q in enumerate(extra)]
        w,v,b,c = weights
        p = expit(np.maximum(encode(trace+[[s['q'],s['y']] for s in steps])@w+b,0)@v+c)
        return bytes(draw(p,None)[0]),steps,None,0
    if a == 'P':
        x = np.array(trace,np.int32)
        ranked = np.empty((1024,12),np.uint8)
        assert lib.scan307(x.ctypes.data,ranked.ctypes.data)==1024
        loss = ranked[:,0]-ranked[0,0]
        body,n = ranked[loss<=1,1:].copy(),int(sum(loss==0))
    else:
        body,n,_ = build(lib,'C' if a=='R' else a,trace,prior,weights)
    tick = clock()
    steps = query(body,n,trace,key,'W',answer,None)['steps']
    return bytes(body[steps[-1]['index']]),steps,body,clock()-tick


def run(root,so,a,block):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    with open('results/r300/tasks.jsonl') as f:
        tasks = [r for r in map(json.loads,f) if r['key']//1000==block]
    assert len(tasks)==128
    start = clock()
    prior = weights = lib = None
    if a!='D':
        lib = ct.CDLL(so)
        lib.bound294.argtypes = [ct.c_int]*3+[ct.c_void_p]*3
        lib.scan307.argtypes = [ct.c_void_p]*2
        lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
        if a=='P':
            assert lib.init307()==1
        if a=='R':
            assert lib.build223(1)==84723248
    if a in 'LD':
        with np.load(f'results/r181/{block-11900}.npz') as f:
            weights = tuple(f[f'arr_{j}'] for j in range(4))
    if a=='E':
        with np.load('results/r181/train.npz') as f:
            prior = f['y'].mean(0)
    setup = clock()-start
    with (root/f'{block}{a}.jsonl').open('x') as dst:
        for r in tasks:
            key,gold = r['key'],r['gold']
            test = words(key,900000000)
            start = clock()
            rng = random.Random(key)
            qs = panel+random.Random(key+1000000).sample(other,16)
            trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
            noise = random.Random(key+620000000)
            def answer(q,j):
                return m.accepts(*gold,m.WORDS[q])^int(noise.random()<.05)
            seen = clock()
            raw,steps,body,active = solve(a,lib,prior,weights,key,trace,answer)
            assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
            model = raw[:10],raw[10]
            ready = clock()
            labels = bytes(m.accepts(*model,x) for x in test)
            end = clock()
            assert trace==r['trace']
            if a in 'PR':
                assert body.tobytes().hex()==r['body'] and raw.hex()==r['steps'][-1]['direct']
            truth = bytes(m.accepts(*gold,x) for x in test)
            print(json.dumps(dict(key=key,setup=setup,observe=seen-start,construct=ready-seen,
                active=active,execute=end-ready,steps=steps,model=raw.hex(),labels=labels.hex(),
                correct=sum(x==y for x,y in zip(labels,truth)),exact=bool(m.equivalent(model,gold)),
                peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)),file=dst)
            assert time.process_time()<40


if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2],sys.argv[3],int(sys.argv[4]))
