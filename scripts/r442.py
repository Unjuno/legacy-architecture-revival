"""Audit bounded replacement and compare R441 resident service paths."""
from collections import OrderedDict
import heapq
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import N, SEEDS, verdict, quantize, score


def source(seed,order):
    return Path('results/r441')/order/f'{seed}.npz'


def collect(root,worker):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(affinity=cpu,python=sys.version,numpy=np.__version__,
                cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
                revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as log:
        for seed in SEEDS:
            for order in ('SM' if seed==44002 else 'MS'):
                with np.load(source(seed,order)) as f:
                    parts = [f['grid'],np.unpackbits(f['tape'],axis=1),f['L'],f['T']]
                    parts.extend(f[a+str(j)] for a in 'LT' for j in range(4))
                raw = subprocess.check_output([worker,str(seed),f'results/r419/80-{seed-2090}.txt'],
                                              input=b''.join(v.tobytes() for v in parts))
                for line in raw.decode().splitlines():
                    r,a,*values = line.split()
                    print(json.dumps([seed,order,int(r),a,*map(int,values)]),file=log,flush=True)
