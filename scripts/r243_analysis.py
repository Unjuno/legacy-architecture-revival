"""Paired round ratios within each fixed task panel."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==63
rng = np.random.default_rng(24302)
blocks = []
for seed in range(24201,24204):
    orders = [[r for r in rows if r['seed']==seed and r['round']==j] for j in range(1,7)]
    assert len({tuple(r['method'] for r in order) for order in orders})==6
    stats = dict(seed=seed)
    times = {}
    for name in ('numpy','choices','bulk'):
        runs = [next(r for r in order if r['method']==name) for order in orders]
        times[name] = np.array([r['ns'] for r in runs])
        stats[name] = {k:np.percentile([r[k] for r in runs],[0,50,100]).tolist()
                       for k in ('ns','prep_ns','kernel_ns') if k=='ns' or name!='numpy'}
    ratios = times['numpy']/times['bulk']
    stats['ratio'] = float(np.median(ratios))
    stats['ci'] = np.quantile(np.median(rng.choice(ratios,(10000,6)),axis=1),[.025,.975]).tolist()
    blocks.append(stats)
    print(seed,[round(stats[k]['ns'][1]/1e6,2) for k in times],stats['ratio'],stats['ci'])
decision = ('PASS' if all(b['ci'][0]>=2 for b in blocks) else
            'FAIL' if all(b['ci'][1]<2 for b in blocks) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(dict(decision=decision,blocks=blocks),f,indent=2)
