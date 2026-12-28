"""Exploratory repeated identical workload. No new draws or timing."""
import numpy as np
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
ix = np.random.default_rng(46698).integers(24,size=(20000,24))
out = {}
for i,dist in enumerate(['uniform','rare']):
    groups = rows[i::2]
    out[dist] = {}
    for arm in 'DH':
        def service(g,a):
            return np.median(g[a]['ns'])/1e6+.04*g[a]['work']
        margins = np.array([service(g,'S')-service(g,arm) for g in groups])
        fit = np.array([np.median(g['fit_ns'])/1e6 for g in groups])
        record = out[dist][arm] = {}
        for n in (1,4,16,100):
            v = n*margins-fit
            record[n] = dict(mean_ms=v.mean(),ci95_ms=np.quantile(
                v[ix].mean(axis=1),[.025,.975]).tolist())
        record['per_block_ms'] = margins.mean()
        record['first_positive_mean'] = (int(fit.mean()/margins.mean())+1
                                         if margins.mean()>0 else None)
with (root/'reuse.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
