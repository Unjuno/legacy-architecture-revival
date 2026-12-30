"""Independent signed elimination and vote replay, plus explicit feature audit."""
from itertools import combinations
import json
import math
from pathlib import Path
import random
import sys
import numpy as np
from r550 import fixture,generate,summarize


def explicit(pool,qs):
    if len(pool)<=7:
        return pool
    x = np.array([[1 if o.index(i)<o.index(j) else -1 for i,j in qs] for o in pool])
    a,b = np.triu_indices(len(qs),1)
    x = np.column_stack([x,x[:,a]*x[:,b]])
    chosen = []
    for k in range(1,8):
        err = len(pool)*(x[chosen].sum(axis=0)+x)-k*x.sum(axis=0)
        cost = (err*err).sum(axis=1)
        cost[chosen] = np.iinfo(np.int64).max
        chosen.append(int(cost.argmin()))
    return [pool[i] for i in sorted(chosen)]


def winners(order,preferred):
    live = np.ones((32,64),dtype=bool)
    for i in order:
        best = live & preferred[i]
        live = np.where(best.any(axis=1)[:,None],best,live)
    assert (live.sum(axis=1)==1).all()
    return live.argmax(axis=1)


def check(r):
    n,w,seed,trial = (r[k] for k in ('n','w','seed','trial'))
    edges,hidden,d,groups = fixture(seed,n,w,trial)
    preferred = [((groups>>i)&1)==(d[i]>0) for i in range(n)]
    assert all(hidden.index(a)<hidden.index(b) for a,b in edges)
    gold = winners(hidden,preferred)
    assert gold.tolist()==r['truth']
    related = set(edges)
    for k in range(n):
        related.update({(i,j) for i in range(n) for j in range(n) if (i,k) in related and (k,j) in related})
    qs = [(a,b) for a,b in combinations(range(n),2) if (a,b) not in related and (b,a) not in related]
    for name,job in r['jobs'].items():
        if name=='dp':
            assert job['states']==(n//w+1)**w
            assert job['total']==math.prod(math.comb(m,n//w) for m in range(n,0,-n//w))
        orders = job['orders']
        assert 1<=len(orders)<=7
        assert all(sorted(o)==list(range(n)) and all(o.index(a)<o.index(b) for a,b in edges) for o in orders)
        if trial==0 and seed==55001:
            rng = random.Random(f'{name}/{seed}/{n}/{w}/{trial}')
            pool = sorted(set(generate(n,edges,name,rng,models[r['fit']])[0]))
            assert [tuple(o) for o in orders]==explicit(pool,qs)
        votes = np.array([winners(o,preferred) for o in orders])
        # There are at most 2^7 distinct partitions of the voters.
        patterns = {}
        for j,(a,b) in enumerate(qs):
            side = tuple(o.index(a)<o.index(b) for o in orders)
            patterns.setdefault(side,j+1)
        def peak(v):
            hist = np.zeros((32,64),dtype=int)
            for values in v:
                hist[np.arange(32),values] += 1
            return hist.max(axis=1),hist.argmax(axis=1)
        top,idx = peak(votes)
        pick = np.zeros(32,dtype=int)
        for side,j in patterns.items():
            mask = np.array(side)
            a,b = qs[j-1]
            x,yes = peak(votes[mask])
            y,no = peak(votes[~mask])
            improve = x+y>top
            pick[improve] = j
            idx[improve] = (yes if hidden.index(a)<hidden.index(b) else no)[improve]
            top = np.maximum(top,x+y)
        assert pick.tolist()==job['picks'] and idx.tolist()==job['pos']
        assert (idx==gold).sum()==job['hits']


root = Path(sys.argv[1])
models = {}
for fit in range(54801,54804):
    with np.load(f'results/r548/{fit}.npz') as f:
        models[fit] = [f[k] for k in f.files]
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==1152
assert len({tuple(r[k] for k in ('n','w','seed','trial')) for r in rows})==1152
for r in rows:
    check(r)
assert summarize(rows)==json.loads((root/'report.json').read_text())
print('Verified 1152 tasks, 147456 policy decisions and 36 explicit selection pools')
