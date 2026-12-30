"""Finite replay and descriptive paired contrasts."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
refs = list(map(json.loads,open('results/r230/runs.jsonl')))
assert len(rows)==len(refs)==384
missing = []
for r,ref in zip(rows,refs):
    assert r['key']==ref['key']
    if not ref['O_hit']:
        missing.append(r)
assert len(missing)==9


def summarize(group,seed=None):
    stats = dict(shared=np.percentile([r['shared'] for r in group],[0,50,100]).tolist())
    if seed:
        ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    for a in ['OO','ON','NO','NN']:
        stats[a] = dict(exact=sum(r[a]['exact'] for r in group),
                        correct=sum(r[a]['correct'] for r in group))
    for a,b in [('OO','NO'),('OO','ON'),('ON','NN'),('NO','NN'),('OO','NN')]:
        diff = np.array([int(r[b]['exact'])-int(r[a]['exact']) for r in group])
        changed = np.array([r[a]['trace']!=r[b]['trace'] for r in group])
        s = stats[a+'_'+b] = dict(transitions=[int((diff==i).sum()) for i in (1,-1,0)],
                                  questions=int(changed.sum()),delta=diff.mean(),
                                  winners=sum(r[a]['model']!=r[b]['model'] for r in group))
        if seed:
            for name,v in [('delta',diff),('questions',changed)]:
                s[name+'_ci'] = np.quantile(v[ix].mean(1),[.025,.975]).tolist()
    return stats


report = dict(all=summarize(rows),excluded=summarize(missing))
report['H06'] = 'PASS' if report['excluded']['NO']['exact']>=5 and not report['all']['OO_NO']['transitions'][1] else 'FAIL'
for i,seed in enumerate(range(22801,22804)):
    group = rows[i*128:i*128+128]
    assert [r['key'] for r in group]==[seed*1000+j for j in range(128)]
    report[seed] = summarize(group,seed)
    print(seed,report[seed]['OO_NO'],report[seed]['OO_ON'])
cost = report['ns_min_median_max'] = {}
for key in ['initial_ns','update_ns','refresh_ns']:
    cost[key] = np.percentile([r[key] for r in rows],[0,50,100]).tolist()
for a in ['OO','ON','NO','NN']:
    for key in ['order_ns','suffix_ns']:
        cost[a+'_'+key] = np.percentile([r[a][key] for r in rows],[0,50,100]).tolist()
print(report['all'],report['excluded']['NO'],report['H06'],cost['refresh_ns'])
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
