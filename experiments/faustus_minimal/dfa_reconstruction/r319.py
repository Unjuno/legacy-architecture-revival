"""Allocate equal row budgets without looking at answers or targets."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r316 import acquire,clock,m,words

ARMS = ('FP','FU','SP','SU','R')


def allocate(arm,sizes,key):
    start = clock()
    counts = [64 if n>=64 else 0 for n in sizes]
    budget = sum(counts)
    if arm=='R':
        pairs = [(i,j) for i,n in enumerate(sizes) for j in range(n)]
        rows = [[] for _ in sizes]
        for i,j in random.Random(key+319000000).sample(pairs,budget):
            rows[i].append(j)
        for v in rows:
            v.sort()
    else:
        if arm[0]=='S':
            counts = [0]*len(sizes)
            left = budget
            while left:
                for i,n in enumerate(sizes):
                    if left and counts[i]<n:
                        counts[i] += 1
                        left -= 1
        rows = []
        for i,(n,k) in enumerate(zip(sizes,counts)):
            if arm[1]=='U':
                order = list(range(n))
                random.Random(key+i+319000000).shuffle(order)
                rows.append(sorted(order[:k]))
            else:
                rows.append(list(range(k)))
    return dict(rows=rows,ns=clock()-start)


def task(r,routes,j):
    key,trace,gold = r['key'],r['trace'],r['gold']
    bank = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)
    n = r['n']
    noise = random.Random(key+620000000)
    flips = [int(noise.random()<.05) for _ in range(8)]
    def answer(q,i):
        return m.accepts(*gold,m.WORDS[q])^flips[i]
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    target = list(gold[0])+[gold[1]]
    matches = np.flatnonzero((bank[:,1:]==target).all(1))
    pos = int(matches[0]) if len(matches) else -1
    group = ('absent' if pos<0 else 'narrow' if pos<n else 'short' if len(bank)-n<64
             else 'prefix' if pos<n+64 else 'tail')
    result = {}
    for a in random.Random(key).sample(ARMS,5):
        tick = clock()
        ids = list(range(n))+[n+x for x in routes[a]['rows'][j]]
        subset = bank[ids]
        steps = acquire(subset,trace,key,answer)['steps']
        t = bytes(subset[steps[-1][2],1:])
        assert len(t)==11 and max(t[:10])<5 and 0<t[-1]<31
        elapsed = clock()-tick
        model = t[:10],t[10]
        labels = bytes(m.accepts(*model,x) for x in test)
        result[a] = dict(steps=steps,model=t.hex(),ns=elapsed,covered=pos in ids,
                         exact=bool(m.equivalent(model,gold)),
                         correct=sum(x==y for x,y in zip(labels,truth)))
    assert result['FP']['steps']==r['arms']['W']['steps']
    return dict(key=key,group=group,arms=result)


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with open('results/r318/batches.jsonl') as src,(root/'batches.jsonl').open('x') as dst:
        for b in map(json.loads,src):
            tasks = b['tasks']
            key = tasks[0]['key']
            sizes = [r['w']-r['n'] for r in tasks]
            routes = {a:allocate(a,sizes,key) for a in random.Random(key).sample(ARMS,5)}
            out = [task(r,routes,j) for j,r in enumerate(tasks)]
            print(json.dumps(dict(routes=routes,tasks=out)),file=dst,flush=True)
            assert time.process_time()<300
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
