"""Exact comparisons with incremental closure and an optional stopping proof."""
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
from r553 import execute

names = ['scan','balanced','cached_scan','cached_balanced','cached_skip','proof']


class Forced(Exception):
    pass


def cached(rows,d,g,oracle,mode,encoder=None):
    if mode in ('scan','balanced'):
        return execute(rows,d,g,oracle,mode)[0]
    pred = [0]*24
    for row in rows:
        prior = 0
        for i in row:
            pred[i] = prior
            prior |= 1<<i
    def certify():
        # Predecessor count strictly increases on every directed edge.
        order = sorted(range(24),key=lambda i:pred[i].bit_count())
        live = list(range(64))
        for i in order:
            keep = [j for j in live if (g[j]>>i&1)==(d[i]>0)]
            live = keep or live
            if len(live)==1:
                break
        w = live[0]
        for rival in g:
            diff = rival^g[w]
            for i in order:
                if diff>>i&1 and (g[w]>>i&1)!=(d[i]>0) and not pred[i]&diff:
                    return
        raise Forced(w)
    def ask(i,j):
        if pred[j]>>i&1:
            return True
        if pred[i]>>j&1:
            return False
        answer = oracle(i,j)
        a,b = (i,j) if answer else (j,i)
        extra = pred[a]|(1<<a)
        for k in range(24):
            if k==b or pred[k]>>b&1:
                pred[k] |= extra
        if mode=='proof':
            certify()
        return answer
    try:
        if mode=='proof':
            certify()
        return execute(rows,d,g,ask,'balanced' if mode=='proof' else mode[7:],encoder)[0]
    except Forced as e:
        return e.args[0]


def trial(seed,j):
    rows,d,g,_,ranks = draw(seed,j,1)
    truth = int((((g[:,None]>>np.arange(24))&1)*d@(1<<(23-ranks[0]))).argmax())
    rows,d,g,rank = rows.tolist(),d.tolist(),g.tolist(),ranks[0].tolist()
    jobs = {}
    for mode in random.Random(f'{seed}:{j}').sample(names,len(names)):
        log = []
        def oracle(i,k):
            yes = rank[i]<rank[k]
            log.append(2*(24*i+k)+yes)
            return yes
        start = now()
        winner = cached(rows,d,g,oracle,mode)
        jobs[mode] = dict(ns=now()-start,calls=log,winner=winner)
    return dict(seed=seed,trial=j,gold=truth,jobs=jobs)


def report(rows):
    assert len(rows)==1024
    counts = {k:np.array([len(r['jobs'][k]['calls']) for r in rows]) for k in names}
    times = {k:np.array([r['jobs'][k]['ns'] for r in rows]) for k in names}
    result = {}
    for k in names:
        result[k] = dict(mean=counts[k].mean(),range=np.quantile(counts[k],[0,.5,.95,1]).tolist(),
                         ns=np.quantile(times[k],[0,.5,1]).tolist(),mean_ns=times[k].mean(),
                         correct=sum(r['jobs'][k]['winner']==r['gold'] for r in rows))
    gates = {}
    for ref,test in [('cached_scan','cached_balanced'),('cached_balanced','proof')]:
        delta = .9*counts[ref]-counts[test]
        rad = t.ppf(.9875,1023)*delta.std(ddof=1)/32
        status = ('FAIL' if delta.mean()+rad<0 or result[test]['correct']!=1024 else
                  'PASS' if delta.mean()-rad>=0 else 'UNCERTAIN')
        gates[test] = dict(status=status,interval=[delta.mean()-rad,delta.mean(),delta.mean()+rad])
    return dict(gates=gates,arms=result)


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(55401,55405):
            for j in range(256):
                rows.append(trial(seed,j))
                print(json.dumps(rows[-1],separators=(',',':')),file=f)
    out = report(rows)
    (root/'report.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    main(Path(sys.argv[1]))
