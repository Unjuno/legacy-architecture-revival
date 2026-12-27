"""Paired uniform accuracy and separately sampled deployment diagnostics."""
from pathlib import Path
import json
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==60
report = {}
for name in ('stop','uniform','active'):
    group = [r[name] for r in rows]
    times = np.array([[np.mean([t for a,t in r['samples'] if a==k])/16000 for k in 'gjwd'] for r in group])
    teacher = sum(times[[r['key']//1000==s for r in rows],:2].sum(0).min() for s in range(24901,24904))
    scored = {k:sum(sum(i==j for i,j in zip(bytes.fromhex(r['truth']),bytes.fromhex(r['labels'][k]),strict=True))
                     for r in group)/(60*1024) for k in 'jwd'}
    report[name] = dict(accuracy=sum(r['hits'] for r in group)/(60<<70),
                        majority=sum(len(r['model']['j'])==26 for r in group),
                        exact_length70=sum(r['hits']==1<<70 for r in group),sampled=scored,
                        mean_us=dict(zip('gjwd',times.mean(0))),speed=teacher/times[:,2].sum(),
                        update_ms=np.mean([r['update_ns'] for r in group])/1e6,
                        compile_ms=np.mean([r['w_ns'] for r in group])/1e6)
blocks = report['blocks'] = []
for seed in range(24901,24904):
    delta = np.array([(r['active']['hits']-r['uniform']['hits'])/(1<<70) for r in rows if r['key']//1000==seed])
    draws = np.random.default_rng(seed).choice(delta,(10000,len(delta))).mean(1)
    blocks.append(dict(seed=seed,n=len(delta),delta=delta.mean(),better=int((delta>0).sum()),
                       worse=int((delta<0).sum()),ci=np.quantile(draws,[.025,.975]).tolist()))
bounds = [b['ci'] for b in blocks]
report['H06'] = ('PASS' if all(.01<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.01 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report)
