"""Matched estimates, keeping calibration cost separate from measured execution."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
data = []
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,r in enumerate(map(json.loads,f)):
        fit = meta['fits'][i//512]
        x = {}
        for a in 'LSCM':
            rec = r[a]
            overhead = meta['setup']+fit['data']+fit['count_ns']+fit['conversion'].get(a,0)
            if a=='M':
                overhead += fit['fit']+fit['convert']
            local = r['common']+rec['acquire']+rec['select']+rec['execute']
            x[a+'local'] = local/1e6
            x[a+'ms'] = (local+overhead/512)/1e6
            x[a+'single'] = (local+overhead)/1e6
            x[a] = int(rec['exact'])
            x[a+'word'] = rec['correct']/128
            lengths = [(q+1).bit_length()-1 for q,y in rec['trace'][36:]]
            x[a+'short'] = sum(n<=6 for n in lengths)
            x[a+'symbols'] = sum(lengths)
            x[a+'changed'] = rec['trace']!=r['L']['trace']
        data.append(x)
assert len(data)==1536
v = {k:np.array([r[k] for r in data]) for k in data[0]}
out = {}
for a in 'LSCM':
    out[a] = dict(exact=int(v[a].sum()),by_seed=v[a].reshape(3,-1).sum(1).tolist(),
                  word=v[a+'word'].mean(),local_ms=v[a+'local'].mean(),
                  charged_ms=v[a+'ms'].mean(),single_ms=v[a+'single'].mean(),
                  short=v[a+'short'].mean(),symbols=v[a+'symbols'].mean(),
                  changed=int(v[a+'changed'].sum()),range_median=np.quantile(v[a+'ms'],[0,.5,1]).tolist())
rng = np.random.default_rng(350)
for a,b in [('C','L'),('C','S'),('M','C'),('Cms','Lms')]:
    left,right = v[a],v[b]
    ratio = a=='Cms'
    draws = []
    for _ in range(100):
        ix = rng.integers(512,size=(100,3,512))+np.arange(3)[None,:,None]*512
        x,y = left[ix].mean((1,2)),right[ix].mean((1,2))
        draws.extend(x/y if ratio else x-y)
    lo,hi = np.quantile(draws,[.005,.995])
    decision = 'UNCERTAIN'
    if lo<hi:
        if (hi<=1.10 if ratio else lo>.005):
            decision = 'PASS'
        elif (lo>1.10 if ratio else hi<.005):
            decision = 'FAIL'
    rec = dict(decision=decision,interval=[lo,hi],
               estimate=left.mean()/right.mean() if ratio else (left-right).mean())
    if not ratio:
        rec.update(gains=int(sum(left>right)),losses=int(sum(left<right)),ties=int(sum(left==right)))
    out[a+'_'+b] = rec
print(json.dumps(out,indent=2))
