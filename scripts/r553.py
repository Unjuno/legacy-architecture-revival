"""Merge only the priority prefix needed for a winner."""
from pathlib import Path
import json
import os
import subprocess
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from r551 import draw

arms = ['full','scan','balanced','skip']


def execute(rows,d,group,ask,mode,encoder=None):
    preferred = encoder(group,d) if encoder else [sum((int((x>>i&1)==(d[i]>0)))<<k for k,x in enumerate(group))
                 for i in range(24)]
    live = (1<<64)-1
    queues = [list(reversed(row)) for row in rows]
    tree = [-1]*16
    def match(a,b):
        if a<0 or b<0:
            return max(a,b)
        return a if ask(queues[a][-1],queues[b][-1]) else b
    def head(k):
        if mode=='skip':
            while queues[k] and live&preferred[queues[k][-1]] in (0,live):
                queues[k].pop()
        return k if queues[k] else -1
    def update(k):
        j = 8+k
        tree[j] = head(k)
        while j>1:
            j //= 2
            tree[j] = match(tree[2*j],tree[2*j+1])
    if mode!='scan':
        for k in range(8):
            tree[8+k] = head(k)
        for j in range(7,0,-1):
            tree[j] = match(tree[2*j],tree[2*j+1])
    used = []
    while True:
        if mode=='scan':
            k = -1
            for j in range(8):
                k = match(k,head(j))
        else:
            k = tree[1]
        if k<0:
            break
        i = queues[k].pop()
        used.append(i)
        live = (live&preferred[i]) or live
        if mode!='full' and live.bit_count()==1:
            break
        if mode=='skip':
            # Retire other stale heads before updating the popped path.
            tree[8+k] = head(k)
            dirty = {8+k}
            for j in range(8):
                if j!=k and queues[j] and live&preferred[queues[j][-1]] in (0,live):
                    tree[8+j] = head(j)
                    dirty.add(8+j)
            while 1 not in dirty:
                dirty = {node//2 for node in dirty}
                for node in sorted(dirty):
                    tree[node] = match(tree[2*node],tree[2*node+1])
        elif mode!='scan':
            update(k)
    assert live.bit_count()==1
    return live.bit_length()-1,used


def trial(seed,j):
    rows,d,g,_,ranks = draw(seed,j,1)
    rows,d,g,rank = rows.tolist(),d.tolist(),g.tolist(),ranks[0].tolist()
    order = sorted(range(24),key=rank.__getitem__)
    gold = max(range(64),key=lambda k:tuple(d[i]*(g[k]>>i&1) for i in order))
    result = {}
    for arm in arms[j%4:]+arms[:j%4]:
        log = []
        def ask(a,b):
            yes = rank[a]<rank[b]
            log.append(2*(24*a+b)+yes)
            return yes
        start = now()
        winner,used = execute(rows,d,g,ask,arm)
        ns = now()-start
        assert arm!='full' or used==order
        result[arm] = dict(calls=log,ns=ns,winner=winner,used=used)
    return dict(seed=seed,trial=j,gold=gold,jobs=result)


def describe(rows):
    counts = {a:np.array([len(r['jobs'][a]['calls']) for r in rows]) for a in arms}
    diff = .75*counts['scan']-counts['balanced']
    radius = t.ppf(.975,len(rows)-1)*diff.std(ddof=1)/np.sqrt(len(rows))
    summary = {}
    for a,c in counts.items():
        jobs = [r['jobs'][a] for r in rows]
        summary[a] = dict(mean=c.mean(),range=np.quantile(c,[0,.5,.95,1]).tolist(),
                          unique=np.mean([len({tuple(sorted(divmod(v//2,24))) for v in job['calls']}) for job in jobs]),
                          exact=all(r['gold']==r['jobs'][a]['winner'] for r in rows),
                          ns=np.quantile([job['ns'] for job in jobs],[0,.5,1]).tolist())
    status = ('FAIL' if diff.mean()+radius<0 or not all(v['exact'] for v in summary.values())
              else 'PASS' if diff.mean()-radius>=0 else 'UNCERTAIN')
    return dict(status=status,contrast=[diff.mean()-radius,diff.mean(),diff.mean()+radius],arms=summary)


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(55301,55305):
            for j in range(1024):
                rows.append(trial(seed,j))
                print(json.dumps(rows[-1],separators=(',',':')),file=f)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,numpy=np.__version__,
                cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    result = describe(rows)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    main(Path(sys.argv[1]))
