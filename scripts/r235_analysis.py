"""Registered paired task bootstrap for R235."""
from pathlib import Path
import json
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==768
arms = 'DMSKB'
times = []
for r in rows:
    samples = np.array([[v/16 for k,v in r['samples'] if k==a] for a in arms])
    assert samples.shape==(5,5) and samples.min()>0
    times.append(samples.mean(1))
times = np.array(times)
report = dict(conversion_mean_ns=np.mean([r['conversion_ns'] for r in rows],0).tolist())
for j,a in enumerate(arms):
    report[a] = dict(mean_us=times[:,j].mean()/1000,
                     words_s=64e9/times[:,j].mean(),
                     range_us=np.percentile(times[:,j]/1000,[0,50,100]).tolist())
    bounds = []
    for b,seed in enumerate(range(23201,23204)):
        sl = slice(256*b,256*(b+1))
        assert [r['key'] for r in rows[sl]]==[seed*1000+i for i in range(256)]
        peaks = [v for k,v in json.load(open(root/f'{seed}.peak')) if k==a]
        assert len(peaks)==3 and min(peaks)>0
        ix = np.random.default_rng(seed).integers(256,size=(10000,256))
        ref,arm = times[sl,0],times[sl,j]
        ci = np.quantile(ref[ix].sum(1)/arm[ix].sum(1),[1/120,119/120]).tolist()
        bounds.append(ci)
        report[a][seed] = dict(peak_KiB=np.median(peaks),ratio=ref.sum()/arm.sum(),ci=ci)
    if a in 'MSK':
        report[a]['decision'] = ('PASS' if all(lo<hi<=.5 for lo,hi in bounds) else
                                 'FAIL' if all(lo>.5 for lo,hi in bounds) else 'UNCERTAIN')
    print(a,round(report[a]['mean_us'],3),report[a].get('decision'),np.round(bounds,3).tolist(),
          [report[a][s]['peak_KiB'].item() for s in range(23201,23204)])
with (root/'audit.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
