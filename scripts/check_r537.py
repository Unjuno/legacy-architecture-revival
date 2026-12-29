"""Independent exhaustive rank/histogram check of prefix optimization."""
import itertools
import json
import math
from pathlib import Path
import random
import statistics
import sys
import numpy as np

root = Path(sys.argv[1])
pool = np.array(list(itertools.permutations(range(8))),dtype=np.int16)


def check(t,groups,model):
    edges = set(map(tuple,t['edges']))
    ranks = pool
    for a,b in sorted(edges):
        ranks = ranks[ranks[:,a]<ranks[:,b]]
    assert len(ranks)==model['n']
    qs = [q for q in itertools.combinations(range(8),2) if q not in edges and q[::-1] not in edges]
    gold = (((np.array(groups)[:,:,None]>>np.arange(8))&1)*t['d']@(128>>ranks.T)).argmax(axis=1)
    ids = np.arange(len(ranks))
    def split(idx,q):
        a,b = qs[q]
        yes = ranks[idx,a]<ranks[idx,b]
        return idx[yes],idx[~yes]
    def votes(idx):
        hist = np.bincount((gold[:,idx]+64*np.arange(len(groups))[:,None]).ravel(),minlength=64*len(groups))
        return hist.reshape(-1,64).max(axis=1)
    def leaf(idx):
        best = votes(idx)
        for q in range(14):
            a,b = split(idx,q)
            if len(a) and len(b):
                best = np.maximum(best,votes(a)+votes(b))
        return best
    def search(idx,d):
        if d==0:
            return leaf(idx).sum(),None
        best,node = -1,None
        for q in range(14):
            a,b = split(idx,q)
            if len(a) and len(b):
                x,left = search(a,d-1)
                y,right = search(b,d-1)
                if x+y>best:
                    best,node = x+y,[q,left,right]
        return (best,node) if node else (votes(idx).sum(),None)
    def apply(idx,node):
        if node is None:
            v = leaf(idx)[0]
            return v,len(idx)*int(v>votes(idx)[0])
        a,b = split(idx,node[0])
        x,u = apply(a,node[1])
        y,v = apply(b,node[2])
        return x+y,u+v
    if len(groups)>1:
        assert search(ids,2)==(model['correct'],model['tree'])
    else:
        return apply(ids,model['tree'])


tasks = [json.loads(line)['task'] for line in Path('results/r509/runs.jsonl').read_text().splitlines()]
trees = list(map(json.loads,(root/'trees.jsonl').read_text().splitlines()))
rng = random.Random(53700)
used = []
for i,t in enumerate(tasks):
    groups = [rng.sample(range(256),64) for _ in range(128)]
    used.append({tuple(sorted(g)) for g in groups})
    if i<8:
        check(t,groups,trees[i])
first = {}
counts = [0]*512
for seed in range(53701,53705):
    rng = random.Random(seed)
    for _ in range(16384):
        i = rng.randrange(512)
        group = rng.sample(range(256),64)
        assert tuple(sorted(group)) not in used[i]
        first.setdefault(i,group)
        counts[i] += 1
rows = list(map(json.loads,(root/'test.jsonl').read_text().splitlines()))
assert len(trees)==len(rows)==512
v,c = [],[]
for i,r in enumerate(rows):
    n = trees[i]['n']
    assert i==r['graph']==trees[i]['graph']
    assert len(r['hits'])==len(r['asks'])==counts[i]
    assert check(tasks[i],[first[i]],trees[i])==(r['hits'][0],r['asks'][0])
    assert all(0<=x<=n for x in r['hits']+r['asks'])
    v.extend(x/n for x in r['hits'])
    c.extend(x/n for x in r['asks'])
m = statistics.mean(v)
rad = math.sqrt(2*statistics.variance(v)*math.log(80)/len(v))+7*math.log(80)/(3*(len(v)-1))
report = json.loads((root/'report.json').read_text())
assert report['status']==('PASS' if m-rad>=.99 else 'FAIL' if m+rad<.99 else 'UNCERTAIN')
for k,x in zip(['mean','radius','calls'],[m,rad,statistics.mean(c)]):
    assert math.isclose(report[k],x)
for records in [trees,rows]:
    times = [r['ns']/1e6 for r in records]
    print('ms total, min, median, max',sum(times),min(times),statistics.median(times),max(times))
print('Verified 8 optima and 512 held-out groups',m-rad,m,m+rad)
