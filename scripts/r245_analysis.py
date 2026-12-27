"""Paired majority-only test and descriptive propagation checks."""
from pathlib import Path
import sys
import json
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert [r['key'] for r in rows]==[s*1000+i for s in range(24201,24204) for i in range(256)]
majority = [r for r in rows if r['16']['majority']]
assert len(majority)==json.load(open('results/r244/tie/audit.json'))['majority']['n']==685


def describe(group,cap):
    arm = [r[cap] for r in group]
    original = [r['16'] for r in group]
    stats = dict(tasks=len(group),majority=sum(a['majority'] for a in arm),
                 included=sum(r['rank'] is not None and r['rank']<=int(cap) for r in group),
                 exact=sum(a['exact'] for a in arm))
    for name,k in [('labels','A'),('student','C')]:
        changed = better = worse = 0
        for a,b,r in zip(arm,original,group):
            y = bytes.fromhex(r['truth'])
            x,z = bytes.fromhex(a[name]),bytes.fromhex(b[name])
            assert len(x)==len(z)==len(y)==64 and max(x)<=1
            assert a[k]==sum(i==j for i,j in zip(x,y))
            changed += sum(i!=j for i,j in zip(x,z))
            better += a[k]>b[k]
            worse += a[k]<b[k]
        stats[k] = dict(correct=sum(a[k] for a in arm),changed=changed,better=better,worse=worse)
    return stats


report = {label:{cap:describe(group,cap) for cap in ('16','64','256','1024')}
          for label,group in [('all',rows),('majority',majority)]}
blocks = []
for seed in range(24201,24204):
    group = [r for r in majority if r['key']//1000==seed]
    diff = np.array([r['1024']['A']-r['16']['A'] for r in group])/64
    draws = np.random.default_rng(seed).choice(diff,(10000,len(diff))).mean(1)
    blocks.append(dict(seed=seed,n=len(diff),delta=float(diff.mean()),
                       ci=np.quantile(draws,[.025,.975]).tolist()))
report['blocks'] = blocks
bounds = [b['ci'] for b in blocks]
report['H11'] = ('PASS' if all(.001<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.001 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
