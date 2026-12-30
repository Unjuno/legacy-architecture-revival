"""Matched inclusion and exact recovery, with separately amortized calibration."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
arms = ['D','LC','EC','LM','EM']
data = []
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,r in enumerate(map(json.loads,f)):
        fit = meta['fits'][i//512]
        x = {}
        for a in arms:
            rec = r[a]
            setup = meta['setup']
            if a!='D':
                setup += fit['data']+(fit['count_ns'] if a[1]=='C' else fit['fit']+fit['convert'])
            local = r['supply']+rec['build']+rec['execute']
            x[a+'local'] = local/1e6
            x[a+'ms'] = (local+setup/512)/1e6
            x[a+'single'] = (local+setup)/1e6
            x[a+'covered'] = int(rec['covered'])
            x[a+'exact'] = int(rec['exact'])
            x[a+'word'] = rec['correct']/128
        data.append(x)
assert len(data)==1536
v = {k:np.array([r[k] for r in data]) for k in data[0]}
out = {}
for a in arms:
    out[a] = dict(covered=int(v[a+'covered'].sum()),exact=int(v[a+'exact'].sum()),
                  exact_by_seed=v[a+'exact'].reshape(3,-1).sum(1).tolist(),
                  word=v[a+'word'].mean(),local_ms=v[a+'local'].mean(),
                  charged_ms=v[a+'ms'].mean(),single_ms=v[a+'single'].mean(),
                  range_median=np.quantile(v[a+'ms'],[0,.5,1]).tolist())
rng = np.random.default_rng(349)
for method,field in [('C','covered'),('C','exact'),('M','covered'),('M','exact'),('C','ms')]:
    a,b = 'E'+method,'L'+method
    left,right = v[a+field],v[b+field]
    ratio = field=='ms'
    draws = []
    for _ in range(100):
        ix = rng.integers(512,size=(100,3,512))+np.arange(3)[None,:,None]*512
        x,y = left[ix].mean((1,2)),right[ix].mean((1,2))
        draws.extend(x/y if ratio else x-y)
    lo,hi = np.quantile(draws,[.005,.995])
    decision = 'UNCERTAIN'
    if lo<hi:
        if (hi<=1 if ratio else lo>.005):
            decision = 'PASS'
        elif (lo>1 if ratio else hi<.005):
            decision = 'FAIL'
    rec = dict(decision=decision,interval=[lo,hi],
               estimate=left.mean()/right.mean() if ratio else (left-right).mean())
    if not ratio:
        rec.update(gains=int(sum(left>right)),losses=int(sum(left<right)),ties=int(sum(left==right)))
    if field=='exact':
        rec.update(gains_from_inclusion=int(sum((left>right)&(v[b+'covered']==0))),
                   losses_from_exclusion=int(sum((left<right)&(v[a+'covered']==0))))
    out[method+'_'+field] = rec
print(json.dumps(out,indent=2))
