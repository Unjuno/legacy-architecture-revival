"""Independent sibling aggregation for R483 and rational capacity tightening."""
from collections import defaultdict
from fractions import Fraction as F
import gzip
import itertools as it
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
root.mkdir()
src = Path('results/r483')
cap = F(3,4)+F(512,48*180)
bounds = {}
for k in (1,2,3,4,5,6,8):
    p = json.loads((src/f'p{k}.json').read_text())
    raw = gzip.open(src/f'out{k}.gz','rb').read()
    assert len(raw)==48*1024
    paths = set()
    for i,(perm,d) in enumerate(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3))):
        for u,v in it.combinations(range(10),2):
            mask = (1<<u)|(1<<v)
            if raw[1024*i+mask]!=i+1:
                continue
            key = ''
            for j in range(9):
                x = p['queries'][key]
                y = tuple(x[r]*s for r,s in zip(perm,d))>(0,0,0)
                key += str(int(y)^((mask>>j)&1))
            assert key not in paths and p['actions'][int(key,2)]==i
            paths.add(key)
    upper = F(p['upper'])-F(k,20)*(1-cap)
    bounds[k] = dict(rational=str(upper),upper=float(upper),correct_pair_paths=len(paths))

questions = [x for x in it.product((-1,0,1),repeat=3) if any(x)]
rules = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
votes = [[tuple(x[j]*s for j,s in zip(p,d))>(0,0,0) for p,d in rules] for x in questions]
price = int(sys.argv[2]) if len(sys.argv)>2 else 2
assert price in (2,3)
scale = 3600//price
scores = {}
with gzip.open('results/r480/leaves.gz','rt') as f:
    for line in f:
        *xs,a,c,e = map(int,line.split())
        misses = [9-sum(z) for z in zip(*(votes[j] for j in xs))]
        del misses[a]
        w = 135*misses.count(0)+misses.count(1)+misses.count(2)
        score = scale*(2*c-99*e)-99*20**9*w
        if score>0:
            scores[bytes(xs)] = score
sizes = [len(scores)]
for _ in range(9):
    parent = defaultdict(dict)
    for xs,value in scores.items():
        for x in set(xs):
            row = parent[xs.replace(bytes([x]),b'',1)]
            q = min(x,25-x)
            row[q] = row.get(q,0)+value
    scores = {p:max(r.values()) for p,r in parent.items()}
    sizes.append(len(scores))
assert F(scores[b''],scale*48*20**9)+cap*price/20==F(bounds[price]['rational'])
status = 'PASS' if F(bounds[price]['rational'])<F(3,5) else 'UNCERTAIN'
print(status,bounds[price])
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(status=status,bounds=bounds,sizes=sizes),indent=2),file=f)
