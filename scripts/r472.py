"""Synthetic priority verification. Only the teacher can see the fourth field."""
import gzip
import itertools
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now

from r471 import ORDERS, QUESTIONS, priority, recover, bind


def certificate(order):
    perm,d = order
    probes = []
    for j in (2,1,0):
        x = [0]*3
        x[perm[j]] = d[j]
        if j<2:
            x[perm[j+1]] = -d[j+1]
        probes.append(tuple(x))
    return probes+[(0,0,0)]


def target(o,rank):
    axes = list(zip(*o))
    if rank is not None:
        axes.insert(rank,(3,1))
    return tuple(zip(*axes))


def trial(o,rank,hidden,mask,random_checks):
    rule = target(o,rank)
    def reply(x,i):
        y = priority(x+(hidden,),rule)
        return 2-y if (mask>>i)&1 else y
    history = []
    def ask(x):
        y = reply(x,len(history))
        history.append((x,y))
        return y
    start = now()
    candidate,_ = recover(ask,'direct')
    base = now()-start
    result = dict(history=history,candidate=candidate,base_ns=base)
    for arm in 'AVR':
        start = now()
        checks = certificate(candidate) if arm=='V' else random_checks if arm=='R' else []
        answers = [(s,reply(s,6+j)) for j,s in enumerate(checks)]
        accept = all(priority(s,candidate)==y for s,y in answers)
        if accept:
            bind(candidate)
        result[arm] = [answers,accept,now()-start]
    return result


def run(root):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    cases = [(None,0,m) for m in [0]+[1<<i for i in range(10)]]
    cases += list(itertools.product(range(4),(0,1),(0,)))
    with (root/'census.jsonl').open('x') as f:
        for i,o in enumerate(ORDERS):
            for rank,h,m in cases:
                checks = random.Random(47200).sample(QUESTIONS,4)
                print(json.dumps([i,rank,h,m,trial(o,rank,h,m,checks)]),file=f)
    with gzip.open(root/'noise.jsonl.gz','xt') as f:
        for seed in range(47201,47233):
            rng = random.Random(seed)
            for i,o in enumerate(ORDERS):
                for j in range(32):
                    checks = rng.sample(QUESTIONS,4)
                    mask = sum(1<<k for k in range(10) if rng.random()<.05)
                    print(json.dumps([seed,i,j,mask,trial(o,None,0,mask,checks)]),file=f)


if __name__=='__main__':
    run(Path(sys.argv[1]))
