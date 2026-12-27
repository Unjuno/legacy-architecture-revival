"""Shared acquisition for direct and assisted decoding."""
from r275 import adapter, original
from r273 import excluded, five_targets
import ctypes as ct
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch
import numpy as np
import r260
from r273 import build, callback, clock, library, m

def features(e):
    z = np.zeros(512)
    z[-1] = 1
    for q,y in e['trace']+e['extra']:
        z[q] += 2*y-1
    return z


def encode(t):
    return np.r_[np.eye(5)[list(t[:10])].ravel(),[(t[10]>>i)&1 for i in range(5)]]


def fit():
    x,y = [],[]
    for name in ('r273','r276',*prior):
        with open('results/'+name+'/runs.jsonl') as src:
            for r in map(json.loads,src):
                x.append(features(r['evidence']))
                y.append(encode([*r['gold'][0],r['gold'][1]]))
    x = np.asarray(x)
    assert x.shape==(3072,512)
    return np.linalg.solve(x.T@x+10*np.eye(512),x.T@y)


def validate(t):
    assert len(t)==11 and max(t[:10])<5 and t[10]<32
    reach = [0]
    for i in reach:
        for j in t[2*i:2*i+2]:
            if j not in reach:
                reach.append(j)
    return len(reach)==5


def readout(e,w,arm):
    if arm=='generate':
        z = features(e)@w
        return bytes([*map(int,z[:50].reshape(10,5).argmax(1)),
                      sum(1<<i for i,p in enumerate(z[50:]) if p>=.5)])
    pool = bytes.fromhex(e['final'])
    costs = e['loss']
    low = min(costs)
    candidates = [pool[12*i+1:12*i+12] for i,c in enumerate(costs) if c==low]
    if arm=='assist' and len(candidates)>1:
        z = features(e)@w
        z[50:] -= .5
        def score(t):
            v = encode(t)
            v[50:] = 2*v[50:]-1
            return v@z
        return max(candidates,key=score)
    return candidates[0]


def main(root,path,extra,*,seed0=27701,prior=(),additional=(),decoder=readout):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = clock()
    w = fit() if len(sys.argv)==4 else None
    fit_ns = clock()-start
    if w is not None:
        np.save(root/'weights.npy',w)
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261','r262','r263','r273','r276',*prior):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    for name in ('r265','r267','r269','r270'):
        with open('results/'+name+'/screen.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    start = clock()
    native,fallbacks = adapter(extra)
    load = clock()-start
    with (root/'runs.jsonl').open('x') as out:
        for seed in range(seed0,seed0+3):
            stream = five_targets(seed,seen)
            for i in range(512):
                key = seed*10000+i
                gold = next(stream)
                with patch.object(r260,'ask',native):
                    e,x = build(lib,None,key,gold,'reference')
                rec = dict(key=key,gold=gold,evidence=e,bank=x['bank'],table=x['table'],
                           ns=x['ns'],arms={})
                arms = ['first','assist','generate',*additional] if w is not None else ['first']
                j = i%len(arms)
                for arm in arms[j:]+arms[:j]:
                    start = clock()
                    t = decoder(e,w,arm)
                    reachable = validate(t)
                    rec['arms'][arm] = dict(table=t.hex(),reachable=reachable,ns=clock()-start)
                assert validate(bytes.fromhex(x['table']))
                print(json.dumps(rec),file=out,flush=True)
                assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                fit_ns=fit_ns,setup_ns=setup,load_ns=load,cpu_s=time.process_time(),fallbacks=len(fallbacks),
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    assert len(sys.argv)==4 or sys.argv[4:]==["--classical"]
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
