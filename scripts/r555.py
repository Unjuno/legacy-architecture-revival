"""Target counterexamples to a provisional winner certificate."""
from pathlib import Path
import json
import os
import random
import subprocess
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from r551 import draw
from r554 import cached

names = ['cached_skip','first','focused']


def initialize(rows,d,g,encoder=None):
    pred,succ = [0]*24,[0]*24
    for row in rows:
        for j,i in enumerate(row):
            pred[i] = sum(1<<x for x in row[:j])
            succ[i] = sum(1<<x for x in row[j+1:])
    pref = encoder(g,d) if encoder else [sum(int((x>>i&1)==(d[i]>0))<<j for j,x in enumerate(g)) for i in range(24)]
    return pred,succ,pref


def insert(pred,succ,a,b):
    left,right = pred[a]|1<<a,succ[b]|1<<b
    assert not left&right
    for i in range(24):
        if left>>i&1:
            succ[i] |= right
        if right>>i&1:
            pred[i] |= left


def probe(pred,succ,pref,mode,table=None):
    if table is not None:
        order = sorted(range(24),key=lambda i:table[pred[i].bit_count()][succ[i].bit_count()])
    else:
        order = sorted(range(24),key=lambda i:(pred[i].bit_count(),-succ[i].bit_count(),i))
    live = (1<<64)-1
    for i in order:
        live = live&pref[i] or live
        if live.bit_count()==1:
            break
    best = 0
    for i in order:
        if pref[i]&live:
            continue
        rivals = pref[i]
        bits = pred[i]
        while bits and rivals:
            bit = bits&-bits
            p = pref[bit.bit_length()-1]
            rivals &= p if live&p else ~p
            bits ^= bit
        if rivals.bit_count()>best:
            best = rivals.bit_count()
            bad,conflicts = i,rivals
            if mode=='first':
                conflicts &= -conflicts
                break
    if not best:
        return live.bit_length()-1
    options = [j for j in order if live&pref[j] and not ((pred[bad]|succ[bad])>>j&1)
               and conflicts&~pref[j]]
    good = options[0] if mode=='first' else max(options,key=lambda j:(conflicts&~pref[j]).bit_count())
    return good,bad


def solve(rows,d,g,oracle,mode,table=None,encoder=None):
    if mode=='cached_skip':
        return cached(rows,d,g,oracle,mode,encoder)
    pred,succ,pref = initialize(rows,d,g,encoder)
    while True:
        action = probe(pred,succ,pref,mode,table)
        if isinstance(action,int):
            return action
        i,j = action
        a,b = (i,j) if oracle(i,j) else (j,i)
        insert(pred,succ,a,b)


def trial(seed,j,arms=names,policy=solve):
    rows,d,g,_,ranks = draw(seed,j,1)
    truth = int((((g[:,None]>>np.arange(24))&1)*d@(1<<(23-ranks[0]))).argmax())
    rows,d,g,rank = rows.tolist(),d.tolist(),g.tolist(),ranks[0].tolist()
    jobs = {}
    for mode in random.Random(f'{seed}:{j}').sample(arms,len(arms)):
        log = []
        def oracle(i,k):
            yes = rank[i]<rank[k]
            log.append(2*(24*i+k)+yes)
            return yes
        start = now()
        winner = policy(rows,d,g,oracle,mode)
        jobs[mode] = dict(ns=now()-start,calls=log,winner=winner)
    return dict(seed=seed,trial=j,gold=truth,jobs=jobs)


def report(rows,arms=names):
    assert len(rows)==1024
    counts = {k:np.array([len(r['jobs'][k]['calls']) for r in rows]) for k in arms}
    result = {}
    for k in arms:
        times = [r['jobs'][k]['ns'] for r in rows]
        result[k] = dict(mean=counts[k].mean(),range=np.quantile(counts[k],[0,.5,.95,1]).tolist(),
                         ns=np.quantile(times,[0,.5,1]).tolist(),mean_ns=np.mean(times),
                         correct=sum(r['jobs'][k]['winner']==r['gold'] for r in rows))
    delta = .9*counts[arms[0]]-counts[arms[-1]]
    rad = t.ppf(.975,1023)*delta.std(ddof=1)/32
    status = ('FAIL' if delta.mean()+rad<0 or result[arms[-1]]['correct']!=1024 else
              'PASS' if delta.mean()-rad>=0 else 'UNCERTAIN')
    return dict(status=status,interval=[delta.mean()-rad,delta.mean(),delta.mean()+rad],arms=result)


def main(root,run=555,arms=names,policy=solve,summarize=report):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(100*run+1,100*run+5):
            for j in range(256):
                rows.append(trial(seed,j,arms,policy))
                print(json.dumps(rows[-1],separators=(',',':')),file=f)
    out = summarize(rows,arms)
    (root/'report.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    main(Path(sys.argv[1]))
