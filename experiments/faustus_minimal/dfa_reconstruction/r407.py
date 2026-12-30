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
from scipy.special import expit
import r396 as base


def build(bank,trace,w,arm,net):
    cost = np.empty(1024,np.int32)
    base.lib.losses(*(a.ctypes.data for a in (bank,trace,w,cost)))
    tables = bank[:,1:]
    if arm=='C':
        return bytes(tables[cost.argmin()])
    mass = np.exp((cost.min()-cost)/1000.)
    design = base.slots(tables)
    p = (mass/mass.sum())@design
    if arm in 'LD':
        a,b,c,d = net
        p = expit(np.maximum(np.r_[np.zeros(511),w/5000.,p]@a+c,0)@b+d)
    if arm=='D':
        return base.decode(p)
    keep = np.flatnonzero(cost<=cost.min()+w.max())
    p = np.clip(p,1e-12,1-1e-12)
    score = design[keep]@np.r_[np.log(p[:50]),np.log(p[50:])-np.log1p(-p[50:])]
    return bytes(tables[keep[score.argmax()]])


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=base.m.cpu_model_name(),affinity=cpu,python=sys.version,
                numpy=np.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'),load_ns=[])
    nets = {}
    for seed in range(39701,39704):
        start = clock()
        with np.load(f'results/r400/{seed}M-40.npz') as f:
            nets[seed] = tuple(f.values())
        meta['load_ns'].append(clock()-start)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for key,_,bank,trace,w,_ in base.read(404):
            words = base.words(key,981000000)
            rng = random.Random(key+407)
            runs = []
            for seed,net in nets.items():
                for rep in range(3):
                    for arm in rng.sample('CQLD',4):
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
