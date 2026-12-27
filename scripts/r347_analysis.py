"""Task-level estimates, with observed symbol and timing costs."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
setup = json.loads((root/'meta.json').read_text())['setup']/384
data = []
with gzip.open(root/'tasks.jsonl.gz','rt') as src:
    for r in map(json.loads,src):
        x = {}
        length = sum((q+1).bit_length()-1 for q,_ in r['prefix'])
        for a in 'SME':
            rec = r[a]
            x[a] = int(rec['exact'])
            x[a+'word'] = rec['correct']/128
            x[a+'symbols'] = length+sum(len(w) for w,y in rec['trace'])
            x[a+'long'] = sum(len(w)==16 for w,y in rec['trace'])
            x[a+'ms'] = (r['common']+setup+rec['build']+rec['execute'])/1e6
        data.append(x)
assert len(data)==1152
v = {k:np.array([r[k] for r in data]) for k in data[0]}
out = {a:dict(exact=int(v[a].sum()),by_seed=v[a].reshape(3,384).sum(1).tolist(),
              word=v[a+'word'].mean(),symbols=v[a+'symbols'].mean(),long=v[a+'long'].mean(),
              ms=v[a+'ms'].mean(),range_median=np.quantile(v[a+'ms'],[0,.5,1]).tolist())
       for a in 'SME'}
rng = np.random.default_rng(347)
for a,b in [('M','S'),('E','M'),('E','S'),('Ems','Sms')]:
    ratio = a=='Ems'
    x,y = v[a],v[b]
    draws = []
    for _ in range(100):
        idx = rng.integers(384,size=(100,3,384))+np.arange(3)[None,:,None]*384
        left,right = x[idx].mean((1,2)),y[idx].mean((1,2))
        draws.extend(left/right if ratio else left-right)
    lo,hi = np.quantile(draws,[.005,.995])
    decision = 'UNCERTAIN'
    if lo<hi:
        if (hi<=1 if ratio else lo>.005):
            decision = 'PASS'
        elif (lo>1 if ratio else hi<.005):
            decision = 'FAIL'
    rec = dict(decision=decision,interval=[lo,hi],estimate=x.mean()/y.mean() if ratio else (x-y).mean())
    if not ratio:
        rec.update(gains=int(sum(x>y)),losses=int(sum(x<y)),ties=int(sum(x==y)))
    out[a+'_'+b] = rec
print(json.dumps(out,indent=2))
