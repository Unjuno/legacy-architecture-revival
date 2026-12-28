"""One-shot query design under a restricted bank posterior."""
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
from r402 import answer,predict


def prepare(bank,trace,w):
    cost = np.empty(1024,np.int32)
    base.lib.losses(*(a.ctypes.data for a in (bank,trace,w,cost)))
    best = int(cost.argmin())
    keep = [best]+[int(i) for i in np.flatnonzero(cost<=cost[best]+w.max()) if i!=best]
    return bank[keep,1:],np.exp((cost[best]-cost[keep])/1000.)


def choose(t,mass,trace,arm,rng,rates=None):
    used = set(trace[:,0])
    unused = np.array([i for i in range(511) if i not in used])
    if arm=='R':
        return int(rng.choice(unused))
    state = np.zeros((511,len(t)),np.uint8)
    idx = np.arange(len(t))
    for i in range(255):
        state[2*i+1] = t[idx,2*state[i]]
        state[2*i+2] = t[idx,2*state[i]+1]
    pred = (t[:,10]>>state[unused])&1
    if arm=='T':
        yes = pred.sum(1,dtype=np.int64)
        score = yes*(len(t)-yes)*np.where(unused<127,98,82)**2
    else:
        err = (np.where(unused<127,.01,.09) if rates is None else rates[unused])[:,None]
        score = sum((mass*np.where(pred==y,1-err,err)).max(1) for y in (0,1))
        score = np.round(score/mass.sum(),12)
    if arm=='G' and score.max()-mass[0]/mass.sum()<.05:
        return -1
    return int(unused[score.argmax()])


def trial(bank,trace,w,arm,seed,key,gold):
    rng = random.Random(key+seed*10**9)
    u = random.Random(key*100000+seed).random()
    start = clock()
    t,mass = prepare(bank,trace,w)
    prepared = clock()
    q,y,i = -1,-1,0
    if len(t)>1:
        if arm!='G' or (.99*mass[1:].max()-.01*mass[0])/mass.sum()>=.05:
            q = choose(t,mass,trace,arm,rng)
    if q>=0:
        y = answer(gold,q,u)
        err = .01 if q<127 else .09
        i = int((mass*np.array([1-err if predict(a,q)==y else err for a in t])).argmax())
    model = bytes(t[i])
    end = clock()
    return [arm,seed,q,y,model.hex(),prepared-start,end-start]


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    meta = dict(cpu=base.m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for key,gold,bank,trace,w,_ in base.read(404):
            rng = random.Random(key+409)
            runs = [trial(bank,trace,w,a,s,key,gold) for s in range(40901,40904)
                    for a in rng.sample('ATR',3)]
            print(json.dumps(dict(key=key,runs=runs)),file=dst)
