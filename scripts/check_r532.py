"""Independent direct partition replay of the R532 oracle and rule trees."""
from collections import Counter
from itertools import combinations,permutations
import json
import math
from pathlib import Path
import random
import numpy as np

root = Path('results/r532')
ranks = np.array(list(permutations(range(8))))
rng = random.Random(53201)
rows = [json.loads(x) for x in (root/'runs.jsonl').read_text().splitlines()]
assert len(rows)==512


def check(t,r,group):
    edges = set(map(tuple,t['edges']))
    pool = ranks
    for i,j in sorted(edges):
        pool = pool[pool[:,i]<pool[:,j]]
    assert len(pool)==r['n']
    qs = [q for q in combinations(range(8),2) if q not in edges and q[::-1] not in edges]
    def winner(order):
        return max(group,key=lambda x:tuple((x>>i&1)*t['d'][i] for i in order))
    truth = [winner(o) for o in pool.argsort(axis=1).tolist()]
    def split(ids,q):
        i,j = q
        return [[k for k in ids if (pool[k,i]<pool[k,j])==b] for b in [True,False]]
    def value(ids,depth,tree=None):
        if not ids:
            return 0
        if depth==0:
            votes = Counter(truth[k] for k in ids)
            return max(votes.values()) if tree is None else votes[winner(tree['rule'])]
        if tree is None:
            return max(sum(value(s,depth-1) for s in split(ids,q)) for q in qs)
        sides = [s for s in split(ids,tree['q']) if s]
        return sum(value(s,depth-1,b) for s,b in zip(sides,tree['branches'],strict=True))
    for d in (1,2):
        ids = range(len(pool))
        assert value(ids,d)==r['limits'][0][d-1]
        for k,node in r['trees'].items():
            assert value(ids,d,node)==r['scores'][k][0][d-1]


for i,line in enumerate(Path('results/r509/runs.jsonl').read_text().splitlines()[:32]):
    check(json.loads(line)['task'],rows[i],rng.sample(range(256),64))
report = json.loads((root/'report.json').read_text())
for name in ['limits',*rows[0]['scores']]:
    scores = [r['limits'] if name=='limits' else r['scores'][name] for r in rows]
    assert np.shape(scores)==(512,32,2)
    means = np.mean([np.mean(s,axis=0)/r['n'] for r,s in zip(rows,scores)],axis=0)
    assert np.allclose(means,report['means'][name],atol=1e-12,rtol=0)
v = report['means']
gap = sum(v[k][1] for k in v if k.startswith('multi'))/3-v['cheap'][1]
radius = math.sqrt(math.log(40)/32768)
assert abs(v['limits'][1]-.99)<radius and report['limit']=='UNCERTAIN'
assert gap-2*radius>.01 and report['transfer']=='PASS'
print('32 independent trees and bounds, all means and decisions verified')
print(np.var([s[1]/r['n'] for r in rows for s in r['limits']]))
