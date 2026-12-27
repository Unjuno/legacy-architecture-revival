"""Paired selector replay and uncertainty for R186."""
import json, random, sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
refs = json.load(open('results/r183/wide.json'))['logs']
old = list(map(json.loads,open('results/r185/runs.jsonl')))
assert len(rows)==len(refs)==len(old)==384
for r,ref,prev in zip(rows,refs,old):
    assert r['key']==prev['key']
    assert list(r)==['key']+random.Random(r['key']).sample('PFL',3)
    for arm in 'PFL':
        x = r[arm]
        assert all(x[k]==ref[k] for k in ('digest','trace','selected','model'))
        assert x['stats']==prev['Z']['stats']
        assert x['total_ns']>=x['scan_ns']+x['ns']>0
    assert r['F']['work']==[1024,0,1024*511]
    n,single,capacity = r['L']['work']
    assert 16<=n<=256 and capacity==256*511
    assert 16*(1024-n)<=single<=16*(1024-16)
report = {}
bounds = []
for block,seed in enumerate(range(18601,18604)):
    batch = rows[128*block:128*(block+1)]
    b = report[seed] = {}
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    for u,v in ('LF','FP','LP'):
        contrast = b[u+v] = {}
        for field in ('ns','total_ns','scan_ns'):
            a,c = np.array([[r[k][field] for r in batch] for k in (u,v)])
            ci = np.quantile(a[ix].sum(1)/c[ix].sum(1),[.025,.975])
            contrast[field] = dict(ratio=a.mean()/c.mean(),ci=ci.tolist(),faster=int(sum(a<c)))
            if field=='ns' and u+v=='LF':
                bounds.append(ci)
report['decision'] = ('PASS' if all(h<=.75 for l,h in bounds) else
                      'FAIL' if all(l>.75 for l,h in bounds) else 'UNCERTAIN')
for k in 'PFL':
    vals = np.array([[r[k][f] for f in ('total_ns','scan_ns','ns')] for r in rows])/1e6
    report[k] = dict(mean_ms=vals.mean(0).tolist(),range_ms=np.quantile(vals,[0,.5,1],axis=0).tolist())
work = np.array([r['L']['work'] for r in rows])
report['lazy_work'] = dict(mean=work.mean(0).tolist(),range=np.quantile(work,[0,.5,1],axis=0).tolist())
print(json.dumps(report,indent=2))
