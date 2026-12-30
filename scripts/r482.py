"""Replay every coordinate frame through the deployed reference runner."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.faustus_minimal.priority_policy import ORDERS,compile_policy,acquire,acquire_balanced


class Fixed:
    def __init__(self,frame):
        self.frame = frame

    def choice(self,options):
        return self.frame


def simulate(policy,order,mask,rng):
    p,d = order
    j = 0
    def ask(x):
        nonlocal j
        y = 1
        for i,s in zip(p,d):
            if x[i]:
                y += s*x[i]
                break
        if mask>>j&1:
            y = 2-y
        j += 1
        return y
    result = acquire(policy,ask) if rng is None else acquire_balanced(policy,ask,rng)
    assert j==10
    return result


def run(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    policy = compile_policy(json.loads(Path('results/r481/policy.json').read_text()))
    times = []
    for seed in range(48201,48204):
        rng = random.Random(seed)
        trial = {}
        for mode in rng.sample(['base','balanced'],2):
            source = rng if mode=='balanced' else None
            start = now()
            for order in ORDERS:
                for mask in range(1024):
                    simulate(policy,order,mask,source)
            trial[mode] = now()-start
        times.append(trial)
    meta['ns'] = times
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ids = {o:i+1 for i,o in enumerate(ORDERS)}
    ids[None] = 0
    with gzip.open(root/'out.gz','xb') as f:
        for frame in ORDERS:
            source = Fixed(frame)
            for order in ORDERS:
                f.write(bytes(ids[simulate(policy,order,m,source)] for m in range(1024)))


if __name__=='__main__':
    run(Path(sys.argv[1]))
