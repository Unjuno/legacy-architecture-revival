"""Same bank and 48 observations, with no target in the construction API."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np

import r396 as base


import sklearn
from sklearn.linear_model import LogisticRegression


def candidates(bank,trace,w,only_c=False):
    cost = np.empty(1024,np.int32)
    base.lib.losses(*(a.ctypes.data for a in (bank,trace,w,cost)))
    best = cost.argmin()
    if only_c:
        return bytes(bank[best,1:])
    keep = np.flatnonzero(cost<=cost[best]+w.max())
    t = bank[keep,1:]
    x = np.zeros((len(t),3))
    x[:,2] = cost[keep]/1000.
    if len(t)>1:
        idx = np.arange(len(t))
        for q,y in trace:
            state = np.zeros(len(t),np.uint8)
            for bit in bin(q+1)[3:]:
                state = t[idx,2*state+int(bit)]
            x[:,int(q>=127)] += ((t[:,10]>>state)&1)!=y
    return t,x,int(np.searchsorted(keep,best))


def build(bank,trace,w,arm,net):
    if arm=='C':
        return candidates(bank,trace,w,True)
    t,x,best = candidates(bank,trace,w)
    coef = net if arm=='P' else -np.log([99,91/9,1])
    score = x@coef
    tied = np.flatnonzero(score>=score.max()-1e-10)
    return bytes(t[best if best in tied else tied[0]])


def train(meta):
    start = clock()
    pairs = []
    for n in (385,388,389,390,392):
        for _,gold,bank,trace,w,_ in base.read(n):
            t,x,_ = candidates(bank,trace,w)
            hit = (t==np.frombuffer(gold,np.uint8)).all(1)
            pairs.append(x[hit]-x[~hit] if hit.any() else np.empty((0,3)))
    assert len(pairs)==1920
    meta.update(prep_ns=clock()-start,eligible=sum(bool(len(p)) for p in pairs),
                pairs=sum(map(len,pairs)),sklearn=sklearn.__version__,fits=[])
    nets = {}
    for seed in range(40801,40804):
        start = clock()
        count = np.bincount(np.random.default_rng(seed).integers(1920,size=1920),minlength=1920)
        weights = np.concatenate([np.full(len(p),k/(2*len(p))) for p,k in zip(pairs,count) if len(p)])
        diff = np.vstack(pairs)
        model = LogisticRegression(fit_intercept=False,tol=1e-9,max_iter=500)
        model.fit(np.vstack([diff,-diff]),np.repeat([1,0],len(diff)),sample_weight=np.tile(weights,2))
        nets[seed] = model.coef_[0]
        meta['fits'].append(dict(seed=seed,coef=nets[seed].tolist(),fit_ns=clock()-start))
    return nets


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=base.m.cpu_model_name(),affinity=cpu,python=sys.version,
                numpy=np.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'),load_ns=[])
    nets = train(meta)
    for seed,coef in nets.items():
        np.save(root/f'{seed}.npy',coef)
        start = clock()
        nets[seed] = np.load(root/f'{seed}.npy')
        meta['load_ns'].append(clock()-start)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for key,_,bank,trace,w,_ in base.read(404):
            words = base.words(key,981000000)
            rng = random.Random(key+408)
            runs = []
            for seed,net in nets.items():
                for rep in range(3):
                    for arm in rng.sample('CPN',3):
                        start = clock()
                        t = build(bank,trace,w,arm,net)
                        built = clock()
                        labels = bytes(base.m.accepts(t[:10],t[10],x) for x in words)
                        end = clock()
                        runs.append([seed,rep,arm,t.hex(),labels.hex(),built-start,end-built])
            print(json.dumps(dict(key=key,runs=runs)),file=dst)


if __name__=='__main__':
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    main(Path(sys.argv[1]))
