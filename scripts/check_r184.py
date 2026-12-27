"""Verify the R183 independently scored ranking, decisions and timing contrasts."""
import sys, random, json
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
ref = json.load(open('results/r183/wide.json'))['logs']
tasks = list(map(json.loads,open('results/r183/tasks.jsonl')))
assert len(rows)==len(tasks)==len(ref)==384
for r,t,old in zip(rows,tasks,ref):
    assert t['key']==r['key']
    assert list(r)==['key']+random.Random(r['key']).sample('WP',2)
    for arm in 'WP':
        x = r[arm]
        assert x['total_ns']>=x['scan_ns']+x['ns']>0
        assert all(x[k]==old[k] for k in ('digest','trace','model','selected'))
    assert r['W']['stats']==[0,0,160675,160675,3705306]
    groups,skipped,visited,leaves,scored = r['P']['stats']
    assert groups==6427 and visited==(groups-skipped)*25
    assert 0<leaves<=visited and 1024<=scored<=30*leaves

report = {}
bounds = []
for block,seed in enumerate(range(18401,18404)):
    batch = rows[128*block:128*(block+1)]
    b = report[seed] = {}
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    for field in ('total_ns','scan_ns','ns'):
        p,w = np.array([[r[k][field] for r in batch] for k in "PW"])
        limits = np.quantile(p[ix].sum(1)/w[ix].sum(1),[.025,.975])
        b[field] = dict(ratio=p.mean()/w.mean(),ci=limits.tolist(),faster=int(sum(p<w)),
                        P=np.quantile(p,[0,.5,1]).tolist(),W=np.quantile(w,[0,.5,1]).tolist())
        if field=='total_ns':
            bounds.append(limits)
report['decision'] = ('PASS' if all(h<=.80 for l,h in bounds) else
                      'FAIL' if all(l>.80 for l,h in bounds) else 'UNCERTAIN')
report['mean_counts'] = np.mean([r['P']['stats'] for r in rows],axis=0).tolist()
meta = json.load(open(root/'meta.json'))
for k in 'WP':
    report[k] = {label:np.mean([r[k][f] for r in rows])/1e6
                 for label,f in [('total_ms','total_ns'),('scan_ms','scan_ns'),('active_ms','ns')]}
    report[k]['batch_with_setup_ms'] = (report[k]['total_ms']*384+
        (meta['setup_ns']+(meta['prepare_ns'] if k=='P' else 0))/1e6)
print(json.dumps(report,indent=2))
