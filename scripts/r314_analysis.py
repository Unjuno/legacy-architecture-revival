"""Paired sequence timings and bootstrap by block."""
import json
from pathlib import Path
import sys
import numpy as np

pairs = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').read_text().splitlines()))
assert len(pairs)==24
out = {}
setup = {}
for a in 'PF':
    setup[a] = np.array([p[a]['setup'] for p in pairs])/1e6
    capacity, = {p[a]['capacity'] for p in pairs}
    scans = np.array([[sum(r[k] for k in ('observe','scan','active','execute'))
                       for r in p[a]['rows']] for p in pairs])/1e6
    times = setup[a][:,None]+np.cumsum(scans,axis=1)
    out[a] = dict(capacity=capacity,mean_peak_KiB=np.mean([p[a]['peak'] for p in pairs]),
                  mean_setup_ms=setup[a].mean(),mean_cumulative_ms=times.mean(0).tolist(),
                  min_median_max_ms=np.quantile(times,[0,.5,1],axis=0).tolist(),
                  mean_scan_ms=np.mean([r['scan'] for p in pairs for r in p[a]['rows']])/1e6)
bounds = []
for i in range(3):
    idx = 8*i+np.random.default_rng(31301+i+314).integers(8,size=(10000,8))
    ratios = setup['P'][idx].mean(1)/setup['F'][idx].mean(1)
    bounds.append(np.quantile(ratios,[.005,.995]).tolist())
out['setup_ci99'] = bounds
ratio = out['capacity_ratio'] = out['P']['capacity']/out['F']['capacity']
out['decision'] = ('PASS' if ratio<.5 and all(hi<.5 for lo,hi in bounds) else
                   'FAIL' if ratio>.5 or all(lo>.5 for lo,hi in bounds) else 'UNCERTAIN')
print(json.dumps(out,indent=2))
