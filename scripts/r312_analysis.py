"""Conditional contrasts for a fixed additional 1312 visits."""
import json
from pathlib import Path
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
old = list(map(json.loads,Path('results/r310/tasks.jsonl').read_text().splitlines()))
assert len(rows)==len(old)==384
out = {}
scores = {}
base = [r['GW'] for r in old]
for a in 'CRL':
    group = [r[a] for r in rows]
    scores[a] = np.array([r['correct'] for r in group])/128
    out[a] = dict(accuracy=scores[a].mean(),graph=sum(r['graph'] for r in group),
                  covered=sum(r['covered'] for r in group),exact=sum(r['exact'] for r in group),
                  mean_distinct=np.mean([r['distinct'] for r in group]),
                  newly_exact=sum(r['exact'] and not b['exact'] for r,b in zip(group,base)),
                  lost_exact=sum(b['exact'] and not r['exact'] for r,b in zip(group,base)))
for x,y in [('R','C'),('L','R')]:
    delta = scores[x]-scores[y]
    intervals = []
    for block,group in enumerate(delta.reshape(3,128),30001):
        idx = np.random.default_rng(block+312).integers(128,size=(10000,128))
        intervals.append(np.quantile(group[idx].mean(1),[.005,.995]).tolist())
    result = dict(mean=delta.mean(),ci99=intervals,better_equal_worse=[
        int((delta>0).sum()),int((delta==0).sum()),int((delta<0).sum())])
    result['decision'] = ('PASS' if all(lo>.02 for lo,hi in intervals) else
                          'FAIL' if all(hi<.02 for lo,hi in intervals) else 'UNCERTAIN')
    out[x+'-'+y] = result
print(json.dumps(out,indent=2))
