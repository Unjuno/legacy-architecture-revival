"""Matched primary contrasts and separate missing-target diagnostics."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
primary = [r for r in rows if r['primary']]
missing = [r for r in rows if not r['present']]
assert len(primary)==768
meta = json.loads((root/'meta.json').read_text())
history = json.loads(Path('results/r181/meta.json').read_text())
out = {}
for group,data in [('primary',primary),('missing',missing)]:
    report = out[group] = dict(n=len(data),absent=sum(not r['present'] for r in data))
    for a in 'BRXAGUK':
        recs = [r[a] for r in data]
        rec = report[a] = dict(exact=sum(t['exact'] for t in recs),
                               word=sum(t['correct'] for t in recs)/128/len(data),
                               errors=sum(t['errors'] for t in recs)/len(data))
        if a in 'RXGUK':
            rec['covered'] = sum(t['covered'] for t in recs)
        if group=='primary':
            costs = []
            for i,r in enumerate(data):
                j = i//256
                local = r['supply']+r[a]['build']+r[a]['execute']
                setup = meta['setup']
                if a in 'AG':
                    setup += meta['load'][j]+history['data_ns']+history['fits'][str(18101+j)]['ns']
                costs.append((local,local+setup/256,local+setup))
            ms = np.array(costs)/1e6
            rec.update(local_ms=ms[:,0].mean(),charged_ms=ms[:,1].mean(),
                       single_ms=ms[:,2].mean(),range_median=np.quantile(ms[:,1],[0,.5,1]).tolist(),
                       by_seed=np.array([r[a]['exact'] for r in data]).reshape(3,-1).sum(1).tolist())
rng = np.random.default_rng(345)
for h,a,b,margin in [('H06','R','B',.005),('H10','G','U',.01),('H08','A','B',-.01)]:
    delta = np.array([int(r[a]['exact'])-int(r[b]['exact']) for r in primary])
    draws = sum(z[rng.integers(256,size=(10000,256))].mean(1) for z in delta.reshape(3,256))/3
    lo,hi = np.quantile(draws,[.005,.995])
    decision = 'UNCERTAIN'
    if lo<hi:
        if lo>margin:
            decision = 'PASS'
        elif hi<margin:
            decision = 'FAIL'
    out[h] = dict(decision=decision,delta=delta.mean(),interval=[lo,hi],
                  gains=int(sum(delta>0)),losses=int(sum(delta<0)),ties=int(sum(delta==0)))
print(json.dumps(out,indent=2))
