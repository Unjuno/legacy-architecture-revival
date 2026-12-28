"""Recalculate transcript replies and full signatures using tuple comparison."""
from collections import Counter,defaultdict
from functools import lru_cache
import gzip
import itertools as it
import json
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
patterns = list(it.product((-1,0,1),repeat=4))
questions = list(it.product((-1,0,1),repeat=3))[:13]


def answer(o,x,rank=None):
    vec = [x[i]*d for i,d in zip(*o)]
    if rank is not None:
        vec.insert(rank,x[3])
    return int(vec>[0]*len(vec))+int(vec>=[0]*len(vec))


@lru_cache(None)
def signature(o,rank):
    return tuple(answer(o,x,rank) for x in patterns)


counts = defaultdict(Counter)
times = defaultdict(list)


def audit(i,rank,h,m,row,draw,key):
    candidate = tuple(map(tuple,row['candidate']))
    assert candidate in orders and len(row['history'])==6
    correct = signature(candidate,None)==signature(orders[i],rank)
    state = ''
    for arm,n in [('A',0),('V',4),('R',4)]:
        checks,accepted,ns = row[arm]
        assert len(checks)==n
        if arm=='R':
            assert [tuple(x) for x,y in checks]==draw
        if arm=='V':
            assert checks[-1][0]==[0,0,0]
            assert [answer(candidate,x) for x,y in checks]==[2,2,2,1]
        for j,(s,y) in enumerate(row['history']+checks):
            clean = answer(orders[i],s+[h],rank)
            assert y==(2-clean if (m>>j)&1 else clean)
        assert accepted==all(answer(candidate,x)==y for x,y in checks)
        mark = ('C' if correct else 'W') if accepted else 'H'
        counts[key][arm+mark] += 1
        state += mark
        if key=='noise':
            times[arm].append(ns+row['base_ns'])
    counts[key]['V'+state[1]+'R'+state[2]] += 1
    return state


cases = [(None,0,m) for m in [0]+[1<<i for i in range(10)]]
cases += list(it.product(range(4),(0,1),(0,)))
with (root/'census.jsonl').open() as f:
    for i in range(48):
        for rank,h,m in cases:
            *ids,row = json.loads(next(f))
            assert ids==[i,rank,h,m]
            key = ('single' if m else 'clean') if rank is None else ('visible' if h else 'latent')
            audit(i,rank,h,m,row,random.Random(47200).sample(questions,4),key)
    assert not f.read()

means = []
with gzip.open(root/'noise.jsonl.gz','rt') as f:
    for seed in range(47201,47233):
        rng = random.Random(seed)
        scores = []
        for i,j in it.product(range(48),range(32)):
            draw = rng.sample(questions,4)
            m = sum(1<<k for k in range(10) if rng.random()<.05)
            *ids,row = json.loads(next(f))
            assert ids==[seed,i,j,m]
            _,v,r = audit(i,None,0,m,row,draw,'noise')
            scores.append(((v=='C')-(r=='C'),(r=='W')-(v=='W')))
        means.append(np.mean(scores,axis=0).tolist())
    assert not f.read()

ix = np.random.default_rng(47299).integers(32,size=(20000,32))
v = np.array(means)
lo,hi = np.quantile(v[ix].mean(axis=1),[.0125,.9875],axis=0)
assert (lo<hi).all()
margin = np.array([.05,0])
out = dict(counts=counts,means=means,mean=v.mean(axis=0).tolist(),lo=lo.tolist(),hi=hi.tolist(),
           median_ns={a:float(np.median(t)) for a,t in times.items()},
           H06='PASS' if (lo>=margin).all() else 'FAIL' if (hi<margin).any() else 'UNCERTAIN',
           H08={k:'PASS' if counts['clean']['VC']==48 and not counts[k]['VW'] else 'FAIL'
                for k in ['single','visible','latent']})
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
print({k:v for k,v in out.items() if k!='means'})
