"""Separate question-stage effects from reranking effects."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==len({r['key'] for r in rows})==60
report = dict(reconstruct_ms=np.mean([r['reconstruct_ns'] for r in rows])/1e6)
for q in ('16','64','256','1024'):
    stats = report[q] = dict(ask_ms=np.mean([r[q]['ask_ns'] for r in rows])/1e6,
                            changed=sum(r[q]['trace']!=r['16']['trace'] for r in rows))
    for width in ('16','1024'):
        group = [r[q][width] for r in rows]
        ref = [r['16'][width] for r in rows]
        stats[width] = dict(accuracy=sum(a['hits'] for a in group)/(60<<70),
            exact=sum(a['exact'] for a in group),included=sum(a['included'] for a in group),
            majority=sum(len(a['bank'])==26 for a in group),
            gained=sum(a['exact'] and not b['exact'] for a,b in zip(group,ref)),
            lost=sum(b['exact'] and not a['exact'] for a,b in zip(group,ref)),
            better=sum(a['hits']>b['hits'] for a,b in zip(group,ref)),
            worse=sum(a['hits']<b['hits'] for a,b in zip(group,ref)),
            update_ms=np.mean([a['total_ns'] for a in group])/1e6)
    print(q,stats)
blocks = report['blocks'] = []
for seed in range(24901,24904):
    delta = np.array([(r['1024']['1024']['hits']-r['16']['1024']['hits'])/(1<<70)
                      for r in rows if r['key']//1000==seed])
    draws = np.random.default_rng(seed).choice(delta,(10000,len(delta))).mean(1)
    blocks.append(dict(seed=seed,n=len(delta),delta=delta.mean(),ci=np.quantile(draws,[.025,.975]).tolist()))
bounds = [b['ci'] for b in blocks]
report['H06'] = ('PASS' if all(.005<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.005 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(blocks,report['H06'])
