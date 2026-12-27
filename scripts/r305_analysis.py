"""Whole-sequence paired intervals. Column zero is one search."""
import json
from pathlib import Path
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').read_text().splitlines()))
assert len(rows)==24
for i,r in enumerate(rows):
    start = (30001+i//8)*1000+12*(1+i%8)
    assert r["keys"] == list(range(start,start+12))
    assert r["order"] == ("RSC","SCR","CRS","SRC","CSR","RCS")[i%6]
    assert all(r[m]["peak_KiB"]>0 for m in "SRC")
out = dict(numpy=np.__version__)
times = {}
for m in 'SRC':
    runs = [r[m] for r in rows]
    setup = np.array([r['setup_ns'] for r in runs])/1e6
    scans = np.array([r['scan_ns'] for r in runs])/1e6
    assert scans.shape==(24,12) and np.all(scans>0) and np.all(setup>=0)
    t = setup[:,None]+np.cumsum(scans,1)
    times[m] = t
    out[m] = dict(mean_setup_ms=setup.mean(),first_ms=scans[:,0].mean(),
                  warm_ms=scans[:,1:].mean(),peak_KiB=np.mean([r['peak_KiB'] for r in runs]),
                  mean_ms=t.mean(0).tolist(),min_median_max_ms=np.quantile(t,[0,.5,1],axis=0).tolist())
idx = np.random.default_rng(305).integers(24,size=(10000,24))
def interval(a,b):
    ratio = a[idx].mean(1)/b[idx].mean(1)
    return np.quantile(ratio,[.005,.995]).tolist()

def peak(m):
    return np.array([r[m]['peak_KiB'] for r in rows])

bounds = [interval(times['C'][:,5],times[m][:,5]) for m in 'SR']
bounds.append(interval(peak('C'),peak('R')))
tests = list(zip(bounds,[1,1,.1]))
out['ci99_time_CS_CR_peak_CR'] = bounds
out['decision'] = ('PASS' if all(b[1]<t for b,t in tests) else
                   'FAIL' if any(b[0]>t for b,t in tests) else 'UNCERTAIN')
print(json.dumps(out,indent=2))
