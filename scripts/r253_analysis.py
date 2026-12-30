"""Measure coverage, retention, uniform accuracy and paired uncertainty."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==len({r['key'] for r in rows})==60
report = dict(pool_targets=sum(r['target_index'] is not None for r in rows),
              reconstruction_ms=np.mean([r['reconstruct_ns'] for r in rows])/1e6)
for policy in ('active','uniform'):
    orig = [r[policy]['16'] for r in rows]
    results = report[policy] = {}
    for n in ('16','64','256','1024'):
        arms = [r[policy][n] for r in rows]
        results[n] = dict(accuracy=sum(a['hits'] for a in arms)/(60<<70),
            included=sum(a['included'] for a in arms),exact=sum(a['exact'] for a in arms),
            majority=sum(len(a['bank'])==26 for a in arms),
            entered=sum(a['included'] and not b['included'] for a,b in zip(arms,orig)),
            recovered=sum(a['exact'] and not b['exact'] for a,b in zip(arms,orig)),
            lost=sum(b['exact'] and not a['exact'] for a,b in zip(arms,orig)),
            better=sum(a['hits']>b['hits'] for a,b in zip(arms,orig)),
            worse=sum(a['hits']<b['hits'] for a,b in zip(arms,orig)),
            mean_ms=np.mean([a['total_ns'] for a in arms])/1e6,
            min_median_max_ms=np.percentile([a['total_ns']/1e6 for a in arms],[0,50,100]).tolist())
blocks = report['blocks'] = []
for seed in range(24901,24904):
    delta = np.array([(r['active']['1024']['hits']-r['active']['16']['hits'])/(1<<70)
                      for r in rows if r['key']//1000==seed])
    draws = np.random.default_rng(seed).choice(delta,(10000,len(delta))).mean(1)
    blocks.append(dict(seed=seed,n=len(delta),delta=delta.mean(),ci=np.quantile(draws,[.025,.975]).tolist()))
bounds = [b['ci'] for b in blocks]
report['H06'] = ('PASS' if all(.005<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.005 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report['pool_targets'],report['blocks'],report['H06'])
for p in ('active','uniform'):
    for n,a in report[p].items():
        print(p,n,*[a[k] for k in ('accuracy','included','exact','majority','entered','recovered','lost','better','worse','mean_ms')])
