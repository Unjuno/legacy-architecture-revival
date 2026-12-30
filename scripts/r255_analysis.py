"""Paired uniform accuracy on the fixed disputed panel."""
from pathlib import Path
import json
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==len(set(r['key'] for r in rows))==60
report = {}
for name in ('balance','short','long'):
    group = [r[name] for r in rows]
    delta = [r[name]['hits']-r['balance']['hits'] for r in rows]
    report[name] = dict(accuracy=sum(a['hits'] for a in group)/(60<<70),
        better=sum(d>0 for d in delta),worse=sum(d<0 for d in delta),
        exact=sum(a['exact'] for a in group),included=sum(a['included'] for a in group),
        majority=sum(len(a['bank'])==26 for a in group),
        zero_gain=sum(s[0]==0 for a in group for s in a['scores']) if name!='balance' else None,
        changed=sum(r[name]['trace']!=r['balance']['trace'] for r in rows),
        ask_ms=np.mean([a['ask_ns'] for a in group])/1e6,
        compile_update_ms=np.mean([a['total_ns'] for a in group])/1e6,
        ask_range_median_ms=np.percentile([a['ask_ns']/1e6 for a in group],[0,50,100]).tolist())
blocks = report['blocks'] = []
for seed in range(24901,24904):
    delta = np.array([(r['long']['hits']-r['balance']['hits'])/(1<<70)
                      for r in rows if r['key']//1000==seed])
    draws = np.random.default_rng(seed).choice(delta,(10000,len(delta))).mean(1)
    blocks.append(dict(seed=seed,n=len(delta),delta=delta.mean(),ci=np.quantile(draws,[.025,.975]).tolist()))
bounds = [b['ci'] for b in blocks]
report['H06'] = ('PASS' if all(.005<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.005 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report)
