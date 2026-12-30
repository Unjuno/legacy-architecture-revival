"""Bootstrap calibration cohorts rather than treating their tasks as independent."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
labels = list(meta['fits'][0])
data = {c:[] for c in labels}
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,row in enumerate(map(json.loads,f)):
        for c in labels:
            fit = meta['fits'][i//16][c]
            r = row[c]
            x = {}
            for a in 'LCPG':
                policy = ('P' if fit['use'] else 'L') if a=='G' else a
                rec = r[policy]
                offline = fit['data']+fit['base']
                if a=='G':
                    offline += fit['gate']
                if policy=='P':
                    offline += fit['fit']
                if a=='C':
                    offline += fit['convert']
                local = r['common']+rec['acquire']+rec['select']+rec['execute']
                x[a+'ms'] = (local+offline/16+meta['setup']/256)/1e6
                x[a+'local'] = local/1e6
                x[a] = int(rec['exact'])
                x[a+'word'] = rec['correct']/128
            data[c].append(x)
assert i==767
out,values = {},{}
for c,rows in data.items():
    v = values[c] = {k:np.array([r[k] for r in rows]) for k in rows[0]}
    out[c] = dict(enabled=sum(block[c]['use'] for block in meta['fits']),
                  split_at_7=sum(block[c]['k']==7 for block in meta['fits']))
    for a in 'LCPG':
        out[c][a] = dict(exact=int(v[a].sum()),by_seed=v[a].reshape(3,-1).sum(1).tolist(),
                         word=v[a+'word'].mean(),charged_ms=v[a+'ms'].mean(),
                         local_ms=v[a+'local'].mean(),range_median=np.quantile(v[a+'ms'],[0,.5,1]).tolist())

rng = np.random.default_rng(352)
idx = rng.integers(16,size=(10000,3,16))+np.arange(3)[None,:,None]*16
for channels,b in [('H','L'),('V','L'),('U','L'),('HVU','P'),('HVU','C')]:
    diff = np.array([values[c+'64']['G']-values[c+'64'][b] for c in channels])
    cohorts = diff.mean(0).reshape(48,16).mean(1)
    lo,hi = np.quantile(cohorts[idx].mean((1,2)),[.005,.995])
    margin = -.01 if channels=='U' else .005
    decision = 'UNCERTAIN'
    if lo<hi:
        if lo>margin:
            decision = 'PASS'
        elif hi<margin:
            decision = 'FAIL'
    out[channels+'_G-'+b] = dict(decision=decision,delta=diff.mean(),interval=[lo,hi],
                                 gains=int((diff>0).sum()),losses=int((diff<0).sum()),
                                 ties=int((diff==0).sum()))
print(json.dumps(out,indent=2))
