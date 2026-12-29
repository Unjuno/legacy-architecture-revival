"""Independent IID panel draw and two-reply precision check."""
from r532 import extensions,missing,ceiling
from pathlib import Path
import json
import math
import os
import random
import subprocess
import sys
import time
import numpy as np


def draws():
    buckets = [[] for _ in range(512)]
    for seed in range(53301,53305):
        rng = random.Random(seed)
        for _ in range(65536):
            k = rng.randrange(512)
            buckets[k].append(bytes(rng.sample(range(256),64)))
    return buckets


def sample(t,groups):
    edges = list(map(tuple,t['edges']))
    ranks = np.argsort(extensions(edges),axis=1)
    n = len(ranks)
    parts = [sum(1<<i for i,v in enumerate(ranks[:,a]<ranks[:,b]) if v) for a,b in missing(edges)]
    counts = []
    for start in range(0,len(groups),32):
        values = np.frombuffer(b''.join(groups[start:start+32]),dtype='u1').reshape(-1,64)
        bits = ((values[:,:,None]>>np.arange(8))&1)*t['d']
        labels = (bits@(128>>ranks.T)).argmax(axis=1)
        counts.extend(ceiling(v.tolist(),parts,(1<<n)-1)[1] for v in labels)
    return n,counts


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = time.perf_counter()
    groups = draws()
    values = []
    with (root/'runs.jsonl').open('x') as f:
        for i,line in enumerate(Path('results/r509/runs.jsonl').read_text().splitlines()):
            n,c = sample(json.loads(line)['task'],groups[i])
            print(json.dumps(dict(graph=i,n=n,correct=c)),file=f,flush=True)
            values.extend(x/n for x in c)
    size = len(values)
    assert size==262144
    v = float(np.var(values,ddof=1))
    mean = math.fsum(values)/size
    radius = math.sqrt(2*v*math.log(80)/size)+7*math.log(80)/(3*(size-1))
    status = 'PASS' if mean+radius<.99 else 'FAIL' if mean-radius>=.99 else 'UNCERTAIN'
    report = dict(mean=mean,variance=v,radius=radius,status=status,seconds=time.perf_counter()-start,
                  revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                  cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                  MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    main(Path(sys.argv[1]))
