"""Audit rotations and estimate the paired compiler ratio."""
from pathlib import Path
import json
import sys
import numpy as np
from test_r266 import records

rows = list(records(Path(sys.argv[1])/'runs.jsonl'))
arms = ['reference','packed','scalar','grouped']
assert len(rows)==384
for i,(r,ref) in enumerate(zip(rows,records('results/r271/runs.jsonl'),strict=True)):
    assert r['key']==ref['key'] and r['table']==ref['table']['256']
    assert bool(r['risk'])==ref['voting']
    assert len(r['scoring'])==8*ref['voting']
    expected = []
    for j in range(4):
        first = (i+j)%4
        expected.extend(arms[first:]+arms[:first])
    assert [k for k,t in r['samples']]==expected
    assert min(t for k,t in r['samples']+r['scoring'])>0
voting = np.array([bool(r['risk']) for r in rows])
out = dict(voting=int(voting.sum()))
means = {}
for name in arms:
    ms = np.array([[t for k,t in r['samples'] if k==name] for r in rows])/1e6
    means[name] = ms.mean(1)
    out[name] = dict(mean_ms=ms.mean(),voting_ms=ms[voting].mean(),
                     min_median_max_ms=np.quantile(ms,[0,.5,1]).tolist())
for mode in range(2):
    us = np.array([t for r in rows for k,t in r['scoring'] if k==mode])/1000
    assert len(us)==4*voting.sum()
    out[arms[mode]]['score_us'] = us.mean()
    out[arms[mode]]['score_median_us'] = np.median(us)
a,b = means['grouped'],means['reference']
rng = np.random.default_rng(272)
draws = []
for _ in range(40):
    ids = rng.integers(128,size=(5000,3,128))+128*np.arange(3)[None,:,None]
    draws.append(a[ids].mean((1,2))/b[ids].mean((1,2)))
lo,hi = np.quantile(draws,[.0125,.9875])
out['ratio'] = dict(point=a.mean()/b.mean(),ci=[lo,hi],
                    by_seed=(a.reshape(3,128).mean(1)/b.reshape(3,128).mean(1)).tolist(),
                    decision='PASS' if hi<=.5 else 'FAIL' if lo>.5 else 'UNCERTAIN')
print(json.dumps(out,indent=2))
