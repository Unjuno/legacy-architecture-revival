"""Independent graph-stratified replay with four-way vote histograms."""
import itertools
import json
import math
from pathlib import Path
import random
import statistics
import numpy as np

root = Path('results/r533')
pool = np.array(list(itertools.permutations(range(8))),dtype=np.int16)
first = {}
sizes = [0]*512
for seed in range(53301,53305):
    rng = random.Random(seed)
    for _ in range(65536):
        i = rng.randrange(512)
        sizes[i] += 1
        first.setdefault(i,rng.sample(range(256),64))
values = []
rows = (root/'runs.jsonl').read_text().splitlines()
assert len(rows)==512
for i,(line,raw) in enumerate(zip(Path('results/r509/runs.jsonl').read_text().splitlines(),rows,strict=True)):
    t = json.loads(line)['task']
    r = json.loads(raw)
    assert r['graph']==i and len(r['correct'])==sizes[i]
    ranks = pool
    for a,b in t['edges']:
        ranks = ranks[ranks[:,a]<ranks[:,b]]
    assert len(ranks)==r['n']
    bits = ((np.array(first[i])[:,None]>>np.arange(8))&1)*t['d']
    winner = ((128>>ranks)@bits.T).argmax(axis=1)
    # Include all observed and inferred pairs as constant questions.
    answers = np.array([ranks[:,a]<ranks[:,b] for a,b in itertools.combinations(range(8),2)],int)
    ids = np.arange(28)[:,None]*128+answers*64+winner
    best = 0
    for side in answers:
        hist = np.bincount((ids+side*3584).ravel(),minlength=7168).reshape(2,28,2,64)
        best = max(best,hist.max(axis=3).sum(axis=2).max(axis=1).sum())
    assert best==r['correct'][0]
    assert all(0<x<=len(ranks) for x in r['correct'])
    values.extend(x/len(ranks) for x in r['correct'])
report = json.loads((root/'report.json').read_text())
n = len(values)
m,v = statistics.mean(values),statistics.variance(values)
d = math.sqrt(2*v*math.log(80)/n)+7*math.log(80)/(3*(n-1))
for k,x in zip(['mean','variance','radius'],[m,v,d]):
    assert math.isclose(report[k],x,rel_tol=1e-12)
assert report['status']==('PASS' if m+d<.99 else 'FAIL' if m-d>=.99 else 'UNCERTAIN')
print(n,m-d,m,m+d,report['status'])
