"""Shared acquisition with a single request-dependent comparison."""
from functools import cache
from pathlib import Path
import json
import math
import os
import subprocess
import sys
import time
import numpy as np
from r534 import draws,extensions,missing,names


def block(labels,parts,trees):
    n = labels.shape[1]
    votes = []
    for row in labels.tolist():
        masks = {}
        for i,w in enumerate(row):
            masks[w] = masks.get(w,0)|(1<<i)
        votes.append(tuple(masks.values()))

    @cache
    def value(s):
        return [max((s&m).bit_count() for m in group) for group in votes]

    @cache
    def live(s):
        base = value(s)
        best = base.copy()
        picks = [-1]*16
        for j,p in enumerate(parts.values()):
            a = s&p
            if not a or a==s:
                continue
            for i,(x,y) in enumerate(zip(value(a),value(s^a))):
                if x+y>best[i]:
                    best[i],picks[i] = x+y,j
        return sum(best),picks

    @cache
    def bound(s,d):
        if d==0:
            return live(s)[0]
        best = 0
        for p in parts.values():
            a = s&p
            if a and a!=s:
                best = max(best,bound(a,d-1)+bound(s^a,d-1))
                if best==16*s.bit_count():
                    break
        return best or live(s)[0]

    def follow(node,s,d):
        p = parts[tuple(node['q'])]
        a = s&p
        if d==2:
            total,picks = live(s)
            shared = sum(value(a))+sum(value(s^a))
            return [(s.bit_count(),sum(value(s)),shared,total,picks)]
        sides = [b for b in (a,s^a) if b]
        return [leaf for c,b in zip(node['branches'],sides,strict=True)
                for leaf in follow(c,b,d+1)]

    full = (1<<n)-1
    out = {}
    for name,node in trees.items():
        leaves = follow(node,full,0)
        assert sum(x[0] for x in leaves)==n
        assert all(x[1]<=x[2]<=x[3] for x in leaves)
        out[name] = leaves
    high = bound(full,2)
    assert max(sum(x[3] for x in leaves) for leaves in out.values())<=high<=16*n
    for fn in [bound,live,value]:
        fn.cache_clear()
    return dict(high=high,leaves=out)


def rates(leaves,n):
    base,shared,live = [sum(x[i] for x in leaves)/(16*n) for i in (1,2,3)]
    calls = sum(x[0]*(16-x[4].count(-1)) for x in leaves)/n
    distinct = sum(x[0]*len(set(x[4])-{-1}) for x in leaves)/n
    return [base,shared,live,calls,distinct]


def summary(rows):
    data = [(b['high']/(16*r['n']),[rates(b['leaves'][k],r['n']) for k in names])
            for r in rows for b in r['blocks']]
    high,policies = map(np.array,zip(*data))
    assert policies.shape==(4096,5,5)
    scores = np.stack([policies[:,2:,2].mean(axis=1),high],axis=1)
    mean = scores.mean(axis=0)
    radius = np.sqrt(2*scores.var(axis=0,ddof=1)*math.log(160)/4096)+7*math.log(160)/(3*4095)
    status = 'PASS' if mean[0]-radius[0]>=.99 else 'FAIL' if mean[1]+radius[1]<.99 else 'UNCERTAIN'
    return dict(status=status,mean=mean.tolist(),radius=radius.tolist(),
                policies=dict(zip(names,policies.mean(axis=0).tolist())))


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = time.perf_counter()
    revision = subprocess.getoutput('git rev-parse HEAD')
    groups = [[] for _ in range(512)]
    for i,g in draws(536,16):
        groups[i].append(g)
    trees = {r['graph']:r['trees'] for r in map(json.loads,Path('results/r535/runs.jsonl').read_text().splitlines())}
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for i,line in enumerate(Path('results/r509/runs.jsonl').read_text().splitlines()):
            if not groups[i]:
                continue
            t = json.loads(line)['task']
            edges = list(map(tuple,t['edges']))
            ranks = np.argsort(extensions(edges),axis=1)
            parts = {(a,b):sum(1<<j for j,v in enumerate(ranks[:,a]<ranks[:,b]) if v)
                     for a,b in missing(edges)}
            bits = ((np.array(groups[i]).reshape(-1,64,1)>>np.arange(8))&1)*t['d']
            labels = (bits@(128>>ranks.T)).argmax(axis=1)
            blocks = [block(l,parts,trees[i]) for l in labels.reshape(-1,16,len(ranks))]
            rows.append(dict(graph=i,n=len(ranks),blocks=blocks))
            print(json.dumps(rows[-1],separators=(',',':')),file=f,flush=True)
    report = summary(rows)
    report.update(revision=revision,seconds=time.perf_counter()-start,python=sys.version,numpy=np.__version__,
                  cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                  MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    main(Path(sys.argv[1]))
