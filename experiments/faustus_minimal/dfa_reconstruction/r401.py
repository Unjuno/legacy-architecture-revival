"""Only rerank tied global optima. No target access in select()."""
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


def select(data,tables,arm,net,seed):
    if len(tables)==1 or arm=='B':
        return 0
    if arm=='R':
        return random.Random(data[0]+seed).randrange(len(tables))
    x,_ = base.features(data)
    if arm=='L':
        w,v,b,c = net
        x = expit(np.maximum(np.r_[np.zeros(511),data[4]/5000.,x]@w+b,0)@v+c)
    p = np.clip(x,1e-12,1-1e-12)
    score = np.r_[np.log(p[:50]),np.log(p[50:])-np.log1p(-p[50:])]
    return int((base.slots(tables)@score).argmax())


def main(root,worker):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=base.m.cpu_model_name(),affinity=cpu,python=sys.version,
                numpy=np.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),load_ns=[])
    # B and H have identical R400 traces and models.
    rows = list(base.read(400))
    wire = b''.join(t[k].tobytes() for t in rows for k in (3,4,2))
    tick = clock()
    lines = subprocess.check_output([worker],input=wire,timeout=300).splitlines()
    meta['worker_ns'] = clock()-tick
    nets = {}
    for seed in range(39701,39704):
        tick = clock()
        with np.load(f'results/r400/{seed}M-40.npz') as f:
            nets[seed] = tuple(f.values())
        meta['load_ns'].append(clock()-tick)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for t,line in zip(rows,lines,strict=True):
            ns,cost,n,*raw = map(int,line.split())
            tables = np.array(raw,np.uint8).reshape(n,11)
            assert bytes(tables[0]).hex()==t[5]
            row = dict(key=t[0],search_ns=ns,cost=cost,tables=tables.tobytes().hex(),runs=[])
            rng = random.Random(t[0]+401)
            for seed,net in nets.items():
                for rep in range(3):
                    for arm in rng.sample('BLQR',4):
                        tick = clock()
                        idx = select(t,tables,arm,net,seed)
                        ns = clock()-tick
                        row['runs'].append([seed,rep,arm,idx,ns])
            print(json.dumps(row,separators=(',',':')),file=dst)
    with (root/'meta.json').open('x') as f:
        print(json.dumps(meta,indent=2),file=f)


if __name__=='__main__':
    base.lib = ct.CDLL(sys.argv[3])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    main(Path(sys.argv[1]),sys.argv[2])
