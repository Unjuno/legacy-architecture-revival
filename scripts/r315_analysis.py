"""Balanced paired bootstrap of sequence means, excluding the first request."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
pairs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
scores = json.loads((root/'scores.json').read_text())
assert len(pairs)==18 and len(scores)==1152
out = dict(exact=sum(r['exact'] for r in scores),accuracy=np.mean([r['correct']/128 for r in scores]))
warm = {}
for a in 'NPF':
    setup = np.array([p[a]['setup'] for p in pairs])/1e6
    capacity, = {p[a]['capacity'] for p in pairs}
    times = np.array([[sum(r[k] for k in ('observe','scan','active','execute'))
                       for r in p[a]['rows']] for p in pairs])/1e6
    cumulative = setup[:,None]+np.cumsum(times,axis=1)
    warm[a] = times[:,1:].mean(1)
    out[a] = dict(capacity=capacity,mean_peak_KiB=np.mean([p[a]['peak'] for p in pairs]),
                  setup_ms=setup.mean(),mean_cumulative_ms=cumulative.mean(0).tolist(),
                  warm_ms=warm[a].mean(),warm_min_median_max_ms=np.quantile(warm[a],[0,.5,1]).tolist(),
                  warm_scan_ms=np.mean([r['scan'] for p in pairs for r in p[a]['rows'][1:]])/1e6)
idx = np.random.default_rng(315).integers(6,size=(10000,3,6))+np.arange(3)[None,:,None]*6
ratios = warm['N'][idx].mean((1,2))/warm['P'][idx].mean((1,2))
lo,hi = np.quantile(ratios,[.005,.995])
out['warm_ci99'] = [lo,hi]
out['warm_ratio'] = warm['N'].mean()/warm['P'].mean()
ratio = out['capacity_ratio'] = out['N']['capacity']/out['P']['capacity']
out['decision'] = ('PASS' if ratio<.85 and hi<1.05 else
                   'FAIL' if ratio>.85 or lo>1.05 else 'UNCERTAIN')
print(json.dumps(out,indent=2))
