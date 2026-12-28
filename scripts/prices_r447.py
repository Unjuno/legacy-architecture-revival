"""Post hoc intersection of strict expected cost inequalities for H."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
report = json.loads((root/'summary.json').read_text())
intervals = []
for g in report['groups']:
    def cpu(a):
        return float(np.median(np.add(g[a]['build'],g[a]['service'])))
    lo,hi = 0.,float('inf')
    for a in 'PTC':
        slope = g[a]['work']-g['H']['work']
        intercept = cpu('H')-cpu(a)
        if slope>0:
            lo = max(lo,intercept/slope)
        elif slope<0:
            hi = min(hi,intercept/slope)
        elif intercept>=0:
            hi = 0.
    assert np.isfinite(hi)
    intervals.append(dict(seed=g['seed'],lower_ns=lo,upper_ns=hi,nonempty=hi>lo))
with (root/'prices.json').open('x') as out:
    print(json.dumps(intervals,indent=2),file=out)
