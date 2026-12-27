"""Post hoc two-stratum sensitivity using fixed J and c, never a decision gate."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
scores = list(map(json.loads,open('results/r237/scores.jsonl')))
groups = [[],[]]
for seed in range(23701,23704):
    runs = [map(json.loads,(p/f'{seed}.jsonl').open()) for p in (root,root/'repeat')]
    for i,(a,b) in enumerate(zip(*runs,strict=True)):
        s = scores[(seed-23701)*256+i]
        assert a['key']==b['key']==s['key']
        times = [np.mean([v for r in (a,b) for k,v in r['samples'] if k==arm])/16000
                 for arm in 'Jc']
        groups[1-s['dominant']].append([s['A'][0],s['C'][0],*times])
assert sum(map(len,groups))==768
rng = np.random.default_rng(23800)
stats = []
for g in groups:
    data = np.array(g)
    draws = [data.mean(0)]
    for _ in range(100):
        draws.extend(data[rng.integers(len(g),size=(100,len(g)))].mean(1))
    stats.append(np.array(draws))
m,u = stats
lo,hi = np.zeros(len(m)),np.ones(len(m))
# Linear margins must each be nonnegative for an admissible mixture.
for v in (lambda x:x[:,0]-.95,lambda x:x[:,1]-x[:,0]+.01,lambda x:x[:,2]-2*x[:,3]):
    y = v(m)
    slope = v(u)-y
    cut = np.divide(-y,slope,out=np.zeros_like(y),where=slope!=0)
    lo = np.where(slope>0,np.maximum(lo,cut),lo)
    hi = np.where(slope<0,np.minimum(hi,cut),hi)
    hi[(slope==0)&(y<0)] = -1
report = dict(majority=m[0].tolist(),unresolved=u[0].tolist(),lower=lo[0],upper=hi[0],
              nonempty_draws=int(np.sum(lo[1:]<=hi[1:])),draws=10000)
print(report)
with (root/'mix.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
