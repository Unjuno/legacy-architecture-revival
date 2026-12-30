"""Prespecified within-channel paired differences at fixed final calibration."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
data = {c:[] for c in 'HVU'}
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,row in enumerate(map(json.loads,f)):
        j = i//256
        old = meta['old'][j]
        for c in data:
            fit = meta['fits'][j][c]
            r = row[c]
            x = {}
            for a in 'LCP':
                rec = r[a]
                offline = meta['setup']+fit['fit']+fit['conversion'].get(a,0)
                if a=='P':
                    offline += old['data']+old['count_ns']
                local = r['common']+rec['acquire']+rec['select']+rec['execute']
                x[a+'ms'] = (local+offline/256)/1e6
                x[a+'local'] = local/1e6
                x[a] = int(rec['exact'])
                x[a+'word'] = rec['correct']/128
                x[a+'short'] = sum(q<127 for q,y in rec['trace'][36:])
            data[c].append(x)
assert i==767
out = {}
values = {}
for c,rows in data.items():
    v = values[c] = {k:np.array([r[k] for r in rows]) for k in rows[0]}
    out[c] = {}
    for a in 'LCP':
        out[c][a] = dict(exact=int(v[a].sum()),by_seed=v[a].reshape(3,-1).sum(1).tolist(),
                         word=v[a+'word'].mean(),short=v[a+'short'].mean(),
                         charged_ms=v[a+'ms'].mean(),local_ms=v[a+'local'].mean(),
                         range_median=np.quantile(v[a+'ms'],[0,.5,1]).tolist())
rng = np.random.default_rng(351)
for c,a,b in ('HCL','VCL','VCP','UCL','VLP'):
    delta = values[c][a]-values[c][b]
    draws = sum(z[rng.integers(256,size=(10000,256))].mean(1) for z in delta.reshape(3,256))/3
    lo,hi = np.quantile(draws,[.005,.995])
    margin = -.01 if c=='U' else .005
    decision = 'UNCERTAIN'
    if lo<hi:
        if lo>margin:
            decision = 'PASS'
        elif hi<margin:
            decision = 'FAIL'
    out[c][a+'-'+b] = dict(decision=decision,delta=delta.mean(),interval=[lo,hi],
                            gains=int(sum(delta>0)),losses=int(sum(delta<0)),ties=int(sum(delta==0)))
print(json.dumps(out,indent=2))
