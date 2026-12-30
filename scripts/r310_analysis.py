"""Paired block intervals conditional on the original fits and transcripts."""
import json
from pathlib import Path
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
out = {}
scores = {}
for a in ('GI','GA','GW','BI','BA','BW'):
    group = [r[a] for r in rows]
    scores[a] = np.array([r['correct'] for r in group])/128
    covered = sum(r['covered'] for r in group)
    exact = sum(r['exact'] for r in group)
    out[a] = dict(accuracy=scores[a].mean(),covered=covered,exact=exact,
                  selection_rate=exact/covered if covered else None,
                  mean_distinct=np.mean([r['distinct'] for r in group]),
                  mean_loss=np.mean([r['loss'] for r in group]))
for x,y in [('GW','GI'),('GW','BW'),('GW','GA'),('GA','GI'),('BW','BI')]:
    delta = scores[x]-scores[y]
    intervals = []
    for block,group in enumerate(delta.reshape(3,128),30001):
        idx = np.random.default_rng(block+310).integers(128,size=(10000,128))
        intervals.append(np.quantile(group[idx].mean(1),[.005,.995]).tolist())
    result = dict(mean=delta.mean(),ci99=intervals,better_equal_worse=[
        int((delta>0).sum()),int((delta==0).sum()),int((delta<0).sum())])
    if x=='GW' and y in ('GI','BW'):
        result['decision'] = ('PASS' if all(lo>.05 for lo,hi in intervals) else
                              'FAIL' if all(hi<.05 for lo,hi in intervals) else 'UNCERTAIN')
    out[x+'-'+y] = result
print(json.dumps(out,indent=2))
