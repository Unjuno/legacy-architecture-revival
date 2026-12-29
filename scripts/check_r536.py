"""Audit conditional live picks using direct order partitions and vote histograms."""
from collections import defaultdict
from itertools import combinations,permutations
from pathlib import Path
import json
import math
import random
import statistics
import sys
import numpy as np


def replay(t,trees,groups):
    edges = set(map(tuple,t['edges']))
    ranks = np.array(list(permutations(range(8))),dtype=np.int16)
    for a,b in sorted(edges):
        ranks = ranks[ranks[:,a]<ranks[:,b]]
    qs = [q for q in combinations(range(8),2) if q not in edges and q[::-1] not in edges]
    bits = ((np.array(groups)[:,:,None]>>np.arange(8))&1)*t['d']
    gold = (bits@(128>>ranks.T)).argmax(axis=1)
    offsets = np.arange(16)[:,None]*64
    def votes(ids):
        return np.bincount((gold[:,ids]+offsets).ravel(),minlength=1024).reshape(16,64).max(axis=1)
    def split(ids,q):
        a,b = q
        yes = ranks[ids,a]<ranks[ids,b]
        return [s for s in (ids[yes],ids[~yes]) if len(s)]
    def leaf(ids):
        return np.array([votes(ids)]+[sum(votes(s) for s in split(ids,q)) for q in qs])
    def best(ids,d):
        if not d:
            return leaf(ids).max(axis=0).sum()
        return max(sum(best(s,d-1) for s in split(ids,q)) for q in qs)
    def follow(ids,node,d):
        if not d:
            v = leaf(ids)
            j = qs.index(tuple(node['q']))+1
            return [[len(ids),v[0].sum(),v[j].sum(),v.max(axis=0).sum(),(v.argmax(axis=0)-1).tolist()]]
        return [x for s,c in zip(split(ids,node['q']),node['branches'],strict=True)
                for x in follow(s,c,d-1)]
    ids = np.arange(len(ranks))
    return dict(high=best(ids,2),leaves={k:follow(ids,node,2) for k,node in trees.items()})


root = Path(sys.argv[1])
rows = {r['graph']:r for r in map(json.loads,(root/'runs.jsonl').read_text().splitlines())}
trees = {r['graph']:r['trees'] for r in map(json.loads,Path('results/r535/runs.jsonl').read_text().splitlines())}
source = Path('results/r509/runs.jsonl').read_text().splitlines()
seen = defaultdict(int)
stats = defaultdict(list)
limits = []
for seed in range(53601,53605):
    rng = random.Random(seed)
    for _ in range(1024):
        i = rng.randrange(512)
        groups = [rng.sample(range(256),64) for _ in range(16)]
        block = rows[i]['blocks'][seen[i]]
        if len(limits)<8:
            assert replay(json.loads(source[i])['task'],trees[i],groups)==block
        seen[i] += 1
        n = rows[i]['n']
        limits.append(block['high']/(16*n))
        for name,leaves in block['leaves'].items():
            assert sum(x[0] for x in leaves)==n
            total = np.zeros(5)
            for size,b,s,l,choices in leaves:
                assert 0<b<=s<=l<=16*size and len(choices)==16
                assert all(-1<=q<14 for q in choices)
                asked = [q for q in choices if q>=0]
                total += [b,s,l,16*size*len(asked),16*size*len(set(asked))]
            stats[name].append(total/(16*n))
            assert stats[name][-1][2]<=limits[-1]<=1
assert seen=={k:len(r['blocks']) for k,r in rows.items()}
report = json.loads((root/'report.json').read_text())
for name,v in stats.items():
    np.testing.assert_allclose(np.mean(v,axis=0),report['policies'][name],rtol=1e-12)
mlp = np.mean([v for k,v in stats.items() if k.startswith('multi')],axis=0)
for j,v in enumerate([mlp[:,2],limits]):
    radius = math.sqrt(statistics.variance(v)*math.log(160)/2048)+7*math.log(160)/12285
    assert math.isclose(report['mean'][j],statistics.mean(v))
    assert math.isclose(report['radius'][j],radius)
print('Verified first eight blocks and all summaries',mlp.mean(axis=0))
