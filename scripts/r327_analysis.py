"""Conditional paired effects and propagation after the first error."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1344
gold = np.array([r['gold'][0] for r in rows])
hit,acc,out = {},{},{}
for a in 'IPCO':
    edge = np.array([r['O'] if a=='O' else list(bytes.fromhex(r[a]['model'])[:10]) for r in rows])
    hit[a] = edge==gold
    rec = out[a] = dict(edge=hit[a].mean(),slots=hit[a].mean(0).tolist(),
                        graphs=int(hit[a].all(1).sum()))
    if a=='O':
        continue
    acc[a] = np.array([r[a]['correct']/128 for r in rows])
    rec.update(word=acc[a].mean(),exact=sum(r[a]['exact'] for r in rows))
    if a!='C':
        local = np.array([r['supply']+r[a]['build']+r[a]['execute'] for r in rows])/1e6
        fixed = [(f['data']+sum(h['ns'] for k,h in f['heads'].items() if k[0] in (a,'M')))/1e6
                 for f in meta['fits']]
        rec.update(local_ms=local.mean(),min_median_max=np.quantile(local,[0,.5,1]).tolist(),
                   fixed_ms=fixed,charged_ms=local.mean()+np.mean(fixed)/448)
out['diagnostic'] = dict(repaired=int((hit['O']&~hit['P']).sum()),
                         broken=int((hit['P']&~hit['O']).sum()))
for h,diff,limit in [('H10',hit['P'].mean(1)-hit['I'].mean(1),.02),
                     ('H08',acc['P']-acc['C'],-.01)]:
    intervals = []
    for j,block in enumerate(diff.reshape(3,448)):
        idx = np.random.default_rng(32701+j).integers(448,size=(10000,448))
        intervals.append(np.quantile(block[idx].mean(1),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in intervals):
        if all(l>limit for l,u in intervals):
            status = 'PASS'
        elif all(u<limit for l,u in intervals):
            status = 'FAIL'
    out[h] = dict(mean=diff.mean(),intervals=intervals,status=status)
print(json.dumps(out,indent=2))
