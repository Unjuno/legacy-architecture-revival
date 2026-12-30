"""Validate rotations, average within task, and resample shared task indices."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r287 import ARMS, bench

root = Path(sys.argv[1])
metric = sys.argv[2]
runs = []
for run in (0,1):
    samples = []
    with (root/f'run{run}.jsonl').open() as f:
        for i,r in enumerate(map(json.loads,f)):
            assert r['key']==(38701+i//768)*1000+i%768
            r["samples"] = [(a,w if metric=="wall" else c) for a,w,c in r["samples"]]
            _,seq = bench.order(r['key'],run,ARMS)
            expected = [m+k for j in range(7) for k in seq[j:]+seq[:j]
                        for m in ('PC' if (i+j+run)%2==0 else 'CP')]
            assert [a for a,v in r['samples']]==expected
            assert min(v for a,v in r['samples'])>0
            samples.append([[sum(t for a,t in r['samples'] if a==m+k)/112000
                             for k in ARMS] for m in 'PC'])
    runs.append(np.array(samples).reshape(3,768,2,7))
times = np.mean(runs,0)


def ratios(x):
    p,c = x[:,0],x[:,1]
    return np.column_stack((c[:,5]/p[:,5],c[:,5]/c[:,:4].min(1),
                            p[:,5]/p[:,:4].min(1),p[:,6]/p[:,5],c[:,6]/c[:,5]))


def pooled(t):
    means = t.mean(1)
    return {m:dict(mean_us=dict(zip(ARMS,means[:,j].mean(0))),
                   speed=means[:,j,:4].min(1).sum()/means[:,j,5].sum(),
                   X_min_median_max_us=np.quantile(t[:,:,j,5],[0,.5,1]).tolist())
            for j,m in enumerate('PC')}


report = dict(aggregate=pooled(times),runs=list(map(pooled,runs)),blocks=[])
fields = ['direct_over_packed','direct_ratio','packed_ratio','packed_duplicate','direct_duplicate']
valid = True
for i,block in enumerate(times):
    seed = 38701+i
    means = block.mean(0)
    point = ratios(means[None])[0]
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(100):
        ix = rng.integers(768,size=(100,768))
        draws.append(ratios(block[ix].mean(1)))
    lo,hi = np.quantile(np.vstack(draws),[.00625,.99375],axis=0)
    rec = dict(seed=seed,fastest=[ARMS[t[:4].argmin()] for t in means])
    for j,k in enumerate(fields):
        rec[k] = [point[j],lo[j],hi[j]]
    report['blocks'].append(rec)
    valid &= bool(np.all(hi>lo) and np.all(np.abs(point[3:]-1)<=.1))
report['control_ok'] = valid
for k,target in [("direct_over_packed",.9),('direct_ratio',.5)]:
    vals = [b[k] for b in report['blocks']]
    report[k] = ('UNCERTAIN' if not valid else 'PASS' if all(v[2]<=target for v in vals)
                 else 'FAIL' if all(v[1]>target for v in vals) else 'UNCERTAIN')
if metric=="cpu":
    report.pop("direct_ratio")
    report.pop("direct_over_packed")
print(json.dumps(report,indent=2))
