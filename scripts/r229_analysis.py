"""Paired timing and finite-census transitions."""
from pathlib import Path
import json
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
refs = list(map(json.loads,open('results/r228/runs.jsonl')))
assert len(rows)==len(refs)==384
for r,ref in zip(rows,refs):
    assert r['key']==ref['key']
    r['initial'] = ref['L']['exact']
    t,mask = ref["gold"]
    loss = 0
    for q,y in ref["trace"]+ref["L"]["extra"]:
        h = 0
        for bit in bin(q+1)[3:]:
            h = t[2*h+int(bit)]
        loss += ((mask>>h)&1)!=y
    r["gap"] = loss-r["first"][0]
    assert r["gap"]>=0
    gold = ref['gold'][0]+[ref['gold'][1]]
    assert r['strict']==(r['model']==gold) and r['naive']==(r['first'][1:]==gold)
    assert r['first'][0]<=r['best']
    if r['best']<=r['cutoff']:
        assert r['first'][0]==r['best']
    if r['before']<0:
        assert not r['initial']


def counts(group):
    out = dict(n=len(group),retained=sum(r['after']>=0 for r in group),
               scans=sum(r['best']>r['cutoff'] for r in group))
    out["unresolved_loss_gap"] = [[r["key"],r["gap"],r["after"]] for r in group if not r["strict"]]
    for a in ('strict','naive'):
        d = [int(r[a])-int(r['initial']) for r in group]
        out[a] = [d.count(v) for v in (1,-1,0)]
    return out


report = dict(all=counts(rows),missing=counts([r for r in rows if r['before']<0]))
assert report['missing']['n']==9
report['H06'] = 'PASS' if report['missing']['strict'][0]>=5 and not report['all']['strict'][1] else 'FAIL'
bounds = []
for b,seed in enumerate(range(22801,22804)):
    group = rows[b*128:b*128+128]
    assert [r['key'] for r in group]==[seed*1000+i for i in range(128)]
    raw = np.array([[[t[a] for a in 'FG'] for t in r['rounds']] for r in group])
    assert raw.shape==(128,3,2) and raw.min()>0
    med = np.median(raw,axis=1)
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    f,g = med[ix].sum(1).T
    ci = np.quantile(g/f,[.025,.975]).tolist()
    bounds.append(ci)
    report[seed] = dict(counts(group),task_ns=np.percentile(med,[0,50,100],axis=0).tolist(),
                        summed_ns=med.sum(0).tolist(),ratio=med[:,1].sum()/med[:,0].sum(),ci=ci)
report['H02'] = ('PASS' if all(l<h<=.5 for l,h in bounds) else
                 'FAIL' if all(l>.5 for l,h in bounds) else 'UNCERTAIN')
with (root/"diagnostic.json").open("x") as fh:
    print(json.dumps(report,indent=2),file=fh)
for block in report.values():
    if isinstance(block,dict):
        del block["unresolved_loss_gap"]
print(report)
with (root/'summary.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
