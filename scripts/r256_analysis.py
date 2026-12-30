"""Rank attribution and paired estimates on the disputed panel."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==len({r['key'] for r in rows})==60
assert all(r['catalogue']==3705306 for r in rows)
report = dict(fallbacks=sum(r['fallback'] for r in rows),
              excluded40=sum(r['rank40']>1024 for r in rows),
              top1024at52=sum(r['rank52']<=1024 for r in rows))
for name in ('frozen','fresh','plain'):
    def elapsed(r):
        if name=='frozen':
            return r['frozen_ns']
        return r['scan_ns']+(r['sort_ns']+r['fallback']*r['audit_ns'] if name=='fresh' else 0)

    pairs = [(r[name],r['frozen']) for r in rows]
    ms = [(elapsed(r)+r[name]['bank_ns']+r[name]['compile_ns'])/1e6 for r in rows]
    report[name] = dict(accuracy=sum(a['hits'] for a,b in pairs)/(60<<70),
        exact=sum(a['exact'] for a,b in pairs),included=sum(a['included'] for a,b in pairs),
        entered=sum(a['included'] and not b['included'] for a,b in pairs),
        gained=sum(a['exact'] and not b['exact'] for a,b in pairs),
        lost=sum(b['exact'] and not a['exact'] for a,b in pairs),
        majority=sum(a['majority'] for a,b in pairs),
        changed=sum(a['table']!=b['table'] for a,b in pairs),
        better=sum(a['hits']>b['hits'] for a,b in pairs),
        worse=sum(a['hits']<b['hits'] for a,b in pairs),
        mean_ms=np.mean(ms),min_median_max_ms=np.percentile(ms,[0,50,100]).tolist())
report['excluded_outcomes'] = {k:sum(r['fresh'][k] for r in rows if r['rank40']>1024)
                               for k in ('included','exact')}
blocks = report['blocks'] = []
for seed in range(24901,24904):
    delta = np.array([(r['fresh']['hits']-r['frozen']['hits'])/(1<<70)
                      for r in rows if r['key']//1000==seed])
    draws = np.random.default_rng(seed).choice(delta,(10000,len(delta))).mean(1)
    blocks.append(dict(seed=seed,n=len(delta),delta=delta.mean(),ci=np.quantile(draws,[.025,.975]).tolist()))
bounds = [b['ci'] for b in blocks]
report['H06'] = ('PASS' if all(.005<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.005 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report)
