"""Paired block analysis for R225."""
import json
import sys
from pathlib import Path

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
arms = ('B','V','C','VC')
assert len(rows) == 384
for row, ref in zip(rows,map(json.loads,open('results/r222/runs.jsonl')),strict=True):
    assert (row['key'],row['digest']) == (ref['key'],ref['digest'])
    w = row['work']
    assert w['B'] == w['C'] and w['V'] == w['VC']
    assert w['B'][1] == w['B'][2] and w['V'][2] <= w['V'][1]
report = {}
bounds = []
for block,seed in enumerate(range(22201,22204)):
    group = rows[128*block:128*(block+1)]
    assert [r['key'] for r in group] == [seed*1000+i for i in range(128)]
    raw = np.array([[[t[a] for a in arms] for t in r['rounds']] for r in group])
    assert raw.shape == (128,5,4) and raw.min() > 0
    times = np.median(raw,axis=1)
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    draws = times[ix].sum(1)
    report[seed] = {}
    for i,a in enumerate(arms):
        ci = np.quantile(draws[:,i]/draws[:,0],[.025,.975]).tolist()
        if a == 'V':
            bounds.append(ci)
        report[seed][a] = dict(sum_ns=int(times[:,i].sum()),
            task_ns=np.percentile(times[:,i],[0,50,100]).tolist(),
            ratio=times[:,i].sum()/times[:,0].sum(),ci=ci,
            work=np.sum([r['work'][a] for r in group],axis=0).tolist())
report['H02'] = ('PASS' if all(l<h<=.90 for l,h in bounds) else
                 'FAIL' if all(l>.90 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
