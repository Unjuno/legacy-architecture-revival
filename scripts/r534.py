"""Three replies with separate or shared question trees."""
from functools import cache
from pathlib import Path
import json
import math
import os
import random
import subprocess
import sys
import time
import numpy as np
from r532 import extensions,missing,names,tree


def draws(run,width):
    for seed in range(run*100+1,run*100+5):
        rng = random.Random(seed)
        for _ in range(1024):
            yield rng.randrange(512),[rng.sample(range(256),64) for _ in range(width)]


def solve(labels,parts):
    n = labels.shape[1]
    votes = []
    for winners in labels.tolist():
        masks = {}
        for i,w in enumerate(winners):
            masks[w] = masks.get(w,0)|(1<<i)
        votes.append(list(masks.values()))

    @cache
    def visit(sub,d):
        best = [max((m&sub).bit_count() for m in group) for group in votes]
        best.append(sum(best))
        full = sub.bit_count()*len(votes)
        if d and best[-1]<full:
            for mask in parts:
                left = mask&sub
                if not left or left==sub:
                    continue
                yes,no = visit(left,d-1),visit(sub^left,d-1)
                for i in range(len(best)):
                    best[i] = max(best[i],yes[i]+no[i])
                if best[-1]==full:
                    break
        return best

    result = visit((1<<n)-1,3)
    visit.cache_clear()
    return result


def prefix(node,depth):
    if not depth:
        return dict(rule=node['rule'])
    return dict(rule=node['rule'],q=list(node['q']),
                branches=[prefix(c,depth-1) for c in node['branches']])


def evaluate(row,archive,groups,models):
    width = len(groups[0])
    t = row['task']
    edges = list(map(tuple,t['edges']))
    ranks = np.argsort(extensions(edges),axis=1)
    n = len(ranks)
    assert n==archive['n']
    parts = [sum(1<<i for i,v in enumerate(ranks[:,a]<ranks[:,b]) if v) for a,b in missing(edges)]
    bits = ((np.array(groups).reshape(-1,64,1)>>np.arange(8))&1)*t['d']
    labels = (bits@(128>>ranks.T)).argmax(axis=1)
    bounds = [solve(l,parts) for l in labels.reshape(-1,width,n)]
    trees = {}
    costs = {}
    def hits(node,ids,d):
        if not d:
            w = (bits[:,:,node['rule']]@(128>>np.arange(8))).argmax(axis=1)
            return (labels[:,ids]==w[:,None]).sum(axis=1)
        a,b = node['q']
        yes = ranks[ids,a]<ranks[ids,b]
        sides = [s for s in (ids[yes],ids[~yes]) if len(s)]
        return sum(hits(c,s,d-1) for c,s in zip(node['branches'],sides,strict=True))
    scores = {}
    for name in names:
        start = time.perf_counter_ns()
        node = tree(edges,name,models,budget=3)
        costs[name] = time.perf_counter_ns()-start
        assert json.loads(json.dumps(prefix(node,2)))==archive['trees'][name]
        trees[name] = node
        scores[name] = np.stack([hits(node,np.arange(n),d).reshape(-1,width).sum(axis=1)
                                 for d in (2,3)],axis=1).tolist()
    for j,b in enumerate(bounds):
        assert max(max(s[j]) for s in scores.values())<=b[-1]<=sum(b[:-1])<=width*n
    return dict(n=n,bounds=bounds,scores=scores,trees=trees,ns=costs)


def summary(rows,width):
    rates = np.array([[sum(b[:-1])/(width*r['n']),b[-1]/(width*r['n'])] for r in rows for b in r['bounds']])
    assert rates.shape==(4096,2)
    mean = rates.mean(axis=0)
    radius = np.sqrt(2*rates.var(axis=0,ddof=1)*math.log(160 if width==4 else 80)/4096)+7*math.log(160 if width==4 else 80)/(3*4095)
    status = ('PASS' if mean[0]-radius[0]>=.99 and mean[1]+radius[1]<.99 else
              'FAIL' if mean[0]+radius[0]<.99 else 'UNCERTAIN')
    if width==16:
        status = "PASS" if mean[1]+radius[1]<.99 else "UNCERTAIN"
    policies = {name:np.mean([np.array(x)/(width*r['n']) for r in rows for x in r['scores'][name]],axis=0).tolist()
                for name in names}
    costs = {name:np.quantile([r['ns'][name] for r in rows],[0,.5,1]).tolist() for name in names}
    return dict(mean=mean.tolist(),radius=radius.tolist(),status=status,policies=policies,tree_ns=costs)


def main(root,run=534):
    width = {534:4,535:16}[run]
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = time.perf_counter()
    revision = subprocess.getoutput('git rev-parse HEAD')
    models = {k:np.fromfile(f'results/r516/{k[5:]}.bin',dtype='<f4') for k in names[2:]}
    buckets = [[] for _ in range(512)]
    for k,g in draws(run,width):
        buckets[k].append(g)
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for i,(line,archive) in enumerate(zip(*(Path(f'results/r{k}/runs.jsonl').read_text().splitlines()
                                               for k in (509,532)),strict=True)):
            if buckets[i]:
                r = evaluate(json.loads(line),json.loads(archive),buckets[i],models)
                rows.append(r)
                print(json.dumps(dict(graph=i,**r)),file=f,flush=True)
    report = summary(rows,width)
    report.update(revision=revision,seconds=time.perf_counter()-start,python=sys.version,numpy=np.__version__,
                  cpu=list(os.sched_getaffinity(0)),hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                  MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    main(Path(sys.argv[1]),*map(int,sys.argv[2:]))
