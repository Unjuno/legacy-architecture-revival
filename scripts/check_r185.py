"""Replay identity, operational counters and paired ratios for R185."""
import json, math, random, sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
wide = json.load(open('results/r183/wide.json'))['logs']
old = list(map(json.loads,open('results/r184/runs.jsonl')))
assert len(rows)==len(wide)==len(old)==384
for r,w,p in zip(rows,wide,old):
    assert r['key']==p['key']
    assert list(r)==['key']+random.Random(r['key']).sample('PMZ',3)
    for arm in 'PMZ':
        x = r[arm]
        assert all(x[k]==w[k] for k in ('digest','trace','selected','model'))
        assert x['stats'][:5]==p['P']['stats']
        _,_,seen,scored,_,early = x['stats']
        assert 0<=early<=seen-scored and (arm=='Z' or early==0)
        assert x['total_ns']>=x['scan_ns']+x['ns']>0

report = {}
intervals = []
for block,seed in enumerate(range(18501,18504)):
    batch = rows[128*block:128*(block+1)]
    b = report[seed] = {}
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    for u,v in ('ZP','MP','ZM'):
        contrast = b[u+v] = {}
        for field in ('total_ns','scan_ns','ns'):
            a,c = np.array([[r[k][field] for r in batch] for k in (u,v)])
            ci = np.quantile(a[ix].sum(1)/c[ix].sum(1),[.025,.975])
            contrast[field] = dict(ratio=a.mean()/c.mean(),ci=ci.tolist(),faster=int(sum(a<c)))
            if field=='total_ns' and u+v=='ZP':
                intervals.append(ci)
report['decision'] = ('PASS' if all(h<=.90 for l,h in intervals) else
                      'FAIL' if all(l>.90 for l,h in intervals) else 'UNCERTAIN')
meta = json.load(open(root/'meta.json'))
for k in 'PMZ':
    vals = np.array([[r[k][f] for f in ('total_ns','scan_ns','ns')] for r in rows])/1e6
    setup = (meta['setup_ns']+meta['prepare_ns']+(meta['panel_ns'] if k!='P' else 0))/1e6
    report[k] = dict(mean_ms=vals.mean(0).tolist(),range_ms=np.quantile(vals,[0,.5,1],axis=0).tolist(),
                     batch_ms=setup+vals[:,0].sum(),mean_stats=np.mean([r[k]['stats'] for r in rows],0).tolist())
    saving = report['P']['mean_ms'][0]-report[k]['mean_ms'][0]
    if k!='P':
        report[k]['break_even_tasks'] = math.ceil(meta['panel_ns']/1e6/saving) if saving>0 else None
print(json.dumps(report,indent=2))
