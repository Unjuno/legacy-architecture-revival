"""Conditional effects of refreshing the pool before four questions."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==len(set(r['key'] for r in rows))==60
report = dict(shared_mean=np.mean([r['shared'] for r in rows]))
for name in ('late','early'):
    group = [r[name] for r in rows]
    stats = report[name] = {k:sum(a[k] for a in group) for k in ('available','retained','exact','majority','fallback')}
    stats['accuracy'] = sum(a['hits'] for a in group)/(60<<70)
    for k in ('pool_ns','ask_ns','final_ns','total_ns'):
        v = [(a[k] if k!='total_ns' else a['pool_ns']+a['ask_ns']+a['final_ns'])/1e6 for a in group]
        stats[k.replace('_ns','_ms')] = [np.mean(v),*np.percentile(v,[0,50,100])]
for k in ('trace','table'):
    report[k+'_changed'] = sum(r['early'][k]!=r['late'][k] for r in rows)
for k in ('hits','exact','retained','available'):
    report[k+'_gains_losses'] = [sum(r[a][k]>r[b][k] for r in rows) for a,b in [('early','late'),('late','early')]]
blocks = report['blocks'] = []
for seed in range(24901,24904):
    delta = np.array([(r['early']['hits']-r['late']['hits'])/(1<<70) for r in rows if r['key']//1000==seed])
    draws = np.random.default_rng(seed).choice(delta,(10000,len(delta))).mean(1)
    blocks.append(dict(seed=seed,n=len(delta),delta=delta.mean(),ci=np.quantile(draws,[.025,.975]).tolist()))
bounds = [b['ci'] for b in blocks]
report['H06'] = ('PASS' if all(.005<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.005 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report)
