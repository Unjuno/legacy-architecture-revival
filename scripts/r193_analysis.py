"""Decompose candidate support, winner changes and tie effects."""
import json
import sys
from pathlib import Path

import numpy as np

root = Path(sys.argv[1])
scores, logs = [list(map(json.loads, (root / name).open()))
                for name in ('scores.jsonl', 'runs.jsonl')]
assert len(scores) == len(logs) == 384
assert [r['key'] for r in scores] == [r['key'] for r in logs]
report = {}
bounds = []
for i in range(3):
    seed = 19301+i
    block = scores[128*i:128*(i+1)]
    assert [r['key'] for r in block] == list(range(seed*1000, seed*1000+128))
    delta = np.array([r['refresh']-r['48'] for r in block])
    draws = np.random.default_rng(seed).choice(delta, size=(10000,128))
    ci = np.quantile(draws.mean(1), [.025,.975]).tolist()
    bounds.append(ci)
    report[seed] = dict(ci=ci, gain=delta.mean(), **{
        k: sum(r[k] for r in block) for k in
        ('included','admitted','48','canonical','refresh','skip')})

for a, b in [('included','admitted'), ('48','canonical'), ('canonical','refresh'), ('48','refresh')]:
    report[a+'_'+b] = {str(x)+str(y): sum(r[a]==x and r[b]==y for r in scores)
                       for x in (0,1) for y in (0,1)}
report['restored_exact'] = sum(not r['included'] and r['refresh'] for r in scores)
report['decision'] = ('PASS' if all(.01 <= l < h for l,h in bounds) else
                      'FAIL' if all(h < .01 for l,h in bounds) else 'UNCERTAIN')
report['common_ns'] = sum(r['scan_ns']+r['48']['extend_ns'] for r in logs)
report['refresh_ns'] = sum(r['48']['refresh_ns'] for r in logs)
report['gate_estimate_ns'] = sum(log['48']['tie_ns' if r['skip'] else 'refresh_ns']
                                 for log,r in zip(logs,scores))
report['refresh_quantiles_ns'] = np.quantile([r['48']['refresh_ns'] for r in logs],
                                            [0,.5,1]).tolist()
with (root/'audit.json').open('x') as out:
    json.dump(report, out, indent=2)
