"""Stratified paired comparisons and per-task construction costs."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
arms = 'DBCMO'
out = {}
data = {c:[] for c in 'UH'}
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,row in enumerate(map(json.loads,f)):
        edges,mask = row['gold']
        for c in data:
            r = row[c]
            bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            x = dict(covered=int((bank[:,1:]==edges+[mask]).all(1).any()))
            fit = meta['fits'][i//512][c]
            offline = dict(C=fit['data']+fit['count_ns'],M=fit['data']+fit['fit']+fit['convert'])
            for a in arms:
                rec = r[a]
                x[a] = int(rec['exact'])
                x[a+'word'] = rec['correct']/128
                x[a+'changed'] = rec['model']!=r['B']['model']
                local = r['supply']+(0 if a=='D' else r['prep'])+rec['build']+rec['execute']
                setup = meta['setup']+offline.get(a,0)
                x[a+'local'] = local/1e6
                x[a+'ms'] = (local+setup/512)/1e6
                x[a+'single'] = (local+setup)/1e6
            data[c].append(x)
assert i==1535
values = {}
for c,rows in data.items():
    v = values[c] = {k:np.array([r[k] for r in rows]) for k in rows[0]}
    out[c] = dict(covered=int(v['covered'].sum()))
    for a in arms:
        out[c][a] = dict(exact=int(v[a].sum()),by_seed=v[a].reshape(3,512).sum(1).tolist(),
                         word=v[a+'word'].mean(),changed=int(v[a+'changed'].sum()),
                         local_ms=v[a+'local'].mean(),charged_ms=v[a+'ms'].mean(),
                         single_ms=v[a+'single'].mean(),range_median=np.quantile(v[a+'ms'],[0,.5,1]).tolist())
rng = np.random.default_rng(348)
for c,a,b in ('UMB','HMB','HMC','HCB'):
    delta = values[c][a]-values[c][b]
    draws = sum(z[rng.integers(512,size=(10000,512))].mean(1) for z in delta.reshape(3,512))/3
    lo,hi = np.quantile(draws,[.005,.995])
    decision = 'UNCERTAIN'
    if lo<hi:
        if lo>.005:
            decision = 'PASS'
        elif hi<.005:
            decision = 'FAIL'
    out[c][a+'-'+b] = dict(decision=decision,delta=delta.mean(),interval=[lo,hi],
                            gains=int(sum(delta>0)),losses=int(sum(delta<0)),ties=int(sum(delta==0)))
print(json.dumps(out,indent=2))
