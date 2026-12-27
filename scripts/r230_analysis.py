"""Finite replay counts and paired descriptive contrasts."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==384
for r,late in zip(rows,map(json.loads,open('results/r229/runs.jsonl')),strict=True):
    assert r['key']==late['key'] and r['O_hit']==(late['before']>=0)
    r['late'] = dict(exact=late['strict'])


def summarize(group,seed=None):
    result = dict(n=len(group),changed=sum(r['O']!=r['N'] for r in group),
                  retained=sum(r['N_hit'] for r in group))
    outcomes = {}
    if seed:
        ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    for a in ('OO','ON','NO','NN','late'):
        y = outcomes[a] = np.array([r[a]['exact'] for r in group],int)
        result[a] = dict(exact=int(y.sum()))
        if a!='late':
            result[a]['correct'] = sum(r[a]['correct'] for r in group)
        if a in ('OO','NN'):
            t = np.array([[p[a[0]] for p in r['rounds']] for r in group])
            assert t.shape==(len(group),3,4) and (t[:,:,:3].sum(2)==t[:,:,3]).all()
            med = np.median(t,axis=1)
            result[a].update(sum_ns=med.sum(0).tolist(),task_ns=np.percentile(med[:,3],[0,50,100]).tolist())
    for a,b in [('OO','NN'),('OO','NO'),('ON','NN'),('OO','ON'),('NO','NN'),('late','NN')]:
        d = outcomes[b]-outcomes[a]
        rec = dict(changes=[int((d==v).sum()) for v in (1,-1,0)],delta=d.mean())
        if seed:
            rec['ci'] = np.quantile(d[ix].mean(1),[.025,.975]).tolist()
        result[a+'_'+b] = rec
    return result


missing = [r for r in rows if not r['O_hit']]
assert len(missing)==9
out = dict(all=summarize(rows),missing=summarize(missing))
out['H06'] = 'PASS' if out['missing']['NN']['exact']>=5 and not out['all']['OO_NN']['changes'][1] else 'FAIL'
for i,seed in enumerate(range(22801,22804)):
    group = rows[128*i:128*(i+1)]
    assert [r['key'] for r in group]==[seed*1000+j for j in range(128)]
    out[seed] = summarize(group,seed)
    print(seed,out[seed]['OO_NN'],out[seed]['ON_NN'])
print(out['H06'],out['all'])
print('excluded',out['missing']['retained'],out['missing']['NN']['exact'])
with (root/'summary.json').open('x') as fh:
    print(json.dumps(out,indent=2),file=fh)
