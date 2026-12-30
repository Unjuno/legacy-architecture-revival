"""Direct partitions over permutations without bitset search or pruning."""
from collections import Counter,defaultdict
from itertools import permutations,combinations
from pathlib import Path
import json
import math
import random
import statistics
import sys
import numpy as np

root = Path(sys.argv[1])
run = int(sys.argv[2]) if len(sys.argv)>2 else 534
width = {534:4,535:16}[run]
rows = {r['graph']:r for r in map(json.loads,(root/'runs.jsonl').read_text().splitlines())}
source = Path('results/r509/runs.jsonl').read_text().splitlines()
pool = np.array(list(permutations(range(8))),dtype=np.int16)


def brute(t,groups):
    edges = set(map(tuple,t['edges']))
    ranks = pool
    for i,j in sorted(edges):
        ranks = ranks[ranks[:,i]<ranks[:,j]]
    qs = [(i,j) for i,j in combinations(range(8),2) if (i,j) not in edges and (j,i) not in edges]
    keys = ((np.array(groups)[:,:,None]>>np.arange(8))&1)*t['d']
    truth = (keys@(128>>ranks.T)).argmax(axis=1).tolist()
    def visit(ids,d):
        if not d:
            votes = [max(Counter(l[i] for i in ids).values()) for l in truth]
            return votes+[sum(votes)]
        candidates = []
        for a,b in qs:
            left,right = [],[]
            for i in ids:
                (left if ranks[i,a]<ranks[i,b] else right).append(i)
            if left and right:
                candidates.append([x+y for x,y in zip(visit(left,d-1),visit(right,d-1))])
        return list(map(max,zip(*candidates))) if candidates else visit(ids,0)
    return visit(range(len(ranks)),3)


seen = defaultdict(int)
rates = [[],[]]
for seed in range(run*100+1,run*100+5):
    rng = random.Random(seed)
    for _ in range(1024):
        i = rng.randrange(512)
        groups = [rng.sample(range(256),64) for _ in range(width)]
        r = rows[i]
        j = seen[i]
        b = r['bounds'][j]
        if len(rates[0])<8:
            assert brute(json.loads(source[i])['task'],groups)==b
        assert all(0<x<=r['n'] for x in b[:-1])
        assert max(max(s[j]) for s in r['scores'].values())<=b[-1]<=sum(b[:-1])
        for k,v in enumerate([sum(b[:-1]),b[-1]]):
            rates[k].append(v/(width*r['n']))
        seen[i] += 1
assert seen=={i:len(r['bounds']) for i,r in rows.items()}
report = json.loads((root/'report.json').read_text())
for j,v in enumerate(rates):
    rad = math.sqrt(statistics.variance(v)*math.log(160 if width==4 else 80)/2048)+7*math.log(160 if width==4 else 80)/12285
    assert math.isclose(report['radius'][j],rad)
    assert math.isclose(report['mean'][j],statistics.mean(v))
for k,v in report['policies'].items():
    for d in range(2):
        avg = statistics.mean(s[d]/(width*r['n']) for r in rows.values() for s in r['scores'][k])
        assert math.isclose(avg,v[d])
print('Checked 8 partitions, 4096 paired blocks and all policy means')
