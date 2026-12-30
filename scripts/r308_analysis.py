"""Conditional paired comparisons, positive differences favor first arm."""
import json
from pathlib import Path
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
scores = {}
summary = {}
for a in 'PD':
    for b in 'DSFMTU':
        arm = a+b
        group = [r[a][b] for r in rows]
        scores[arm] = np.array([r['correct'] for r in group])/128
        summary[arm] = dict(accuracy=scores[arm].mean(),exact=sum(r['exact'] for r in group))
out = dict(summary=summary,comparisons={})
for first,second in [('PD','PS'),('PD','DD'),('PS','DS'),('PF','PD'),('PM','PD'),
                     ('PT','PD'),('PU','PD'),('DF','DD'),('DS','DD')]:
    delta = scores[first]-scores[second]
    result = dict(mean=delta.mean(),better_equal_worse=[int((delta>0).sum()),
                  int((delta==0).sum()),int((delta<0).sum())],ci99=[])
    for block,group in enumerate(delta.reshape(3,128),30001):
        idx = np.random.default_rng(block+308).integers(128,size=(10000,128))
        result['ci99'].append(np.quantile(group[idx].mean(1),[.005,.995]).tolist())
    threshold = {('PD','PS'):-.01,('PD','DD'):.05}.get((first,second))
    if threshold is not None:
        result['decision'] = ('PASS' if all(lo>threshold for lo,hi in result['ci99'])
                              else 'FAIL' if all(hi<threshold for lo,hi in result['ci99'])
                              else 'UNCERTAIN')
    out['comparisons'][first+'-'+second] = result
print(json.dumps(out,indent=2))
