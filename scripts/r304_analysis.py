"""Whole-sequence paired intervals. Column zero is one search."""
import json
from pathlib import Path
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').read_text().splitlines()))
assert len(rows)==24
out = dict(blocks=[],numpy=np.__version__)
times = {}
for m in 'SR':
    runs = [r[m] for r in rows]
    setup = np.array([r['setup_ns'] for r in runs])/1e6
    scans = np.array([r['scan_ns'] for r in runs])/1e6
    assert scans.shape==(24,12) and np.all(scans>0) and np.all(setup>=0)
    t = setup[:,None]+np.cumsum(scans,1)
    times[m] = t
    out[m] = dict(mean_setup_ms=setup.mean(),first_ms=scans[:,0].mean(),
                  warm_ms=scans[:,1:].mean(),peak_KiB=np.mean([r['peak_KiB'] for r in runs]),
                  mean_ms=t.mean(0).tolist(),min_median_max_ms=np.quantile(t,[0,.5,1],axis=0).tolist())
s,r = times['S'],times['R']
out['first_resident_win'] = [next((j+1 for j,x in enumerate(row) if x>0),None) for row in s-r]
out['resident_wins'] = (s>r).sum(0).tolist()
for j in range(3):
    seed = 30001+j
    ix = np.random.default_rng(seed).integers(8,size=(10000,8))+8*j
    ix = np.vstack((np.arange(8)+8*j,ix))
    ratio = s[ix].mean(1)/r[ix].mean(1)
    out['blocks'].append(dict(seed=seed,ratios=np.column_stack(
        (ratio[0],np.quantile(ratio[1:],[.005,.995],axis=0).T)).tolist()))
six,seven = np.array([b['ratios'][5:7] for b in out['blocks']]).transpose(1,2,0)
out['H09'] = ('PASS' if all(six[2]<1) and all(seven[1]>1)
              else 'FAIL' if all(six[1]>1) or all(seven[2]<1) else 'UNCERTAIN')
print(json.dumps(out,indent=2))
