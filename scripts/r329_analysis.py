"""Topology survival and paired contrasts conditional on shared fits."""
import json
from pathlib import Path
import sys
import numpy as np

extended = '--evidence' in sys.argv
offset = 128 if extended else 0
root = Path(sys.argv[1])
source = Path('results/r327_retry')
meta = json.loads((root/'meta.json').read_text())
prior = json.loads((source/'meta.json').read_text())
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
old = [r for j,r in enumerate(map(json.loads,(source/'tasks.jsonl').read_text().splitlines())) if offset<=j%448<offset+128]
assert len(old)==len(rows)==384
fixed = np.array([p['data']+sum(h['ns'] for h in f)
                  for p,f in zip(prior['fits'],meta['fits'],strict=True)])/1e6
out = dict(fixed_ms=fixed.tolist())
acc,cost = {},{}
for a in ('CHBG' if extended else 'RLCH'):
    group = [r[a] for r in rows]
    survival = np.zeros(10,int)
    selected = 0
    for rec,r in zip(group,old):
        target = bytes(r['gold'][0])
        for n,raw in enumerate(rec['history'],1):
            data = bytes.fromhex(raw)
            survival[n-1] += any(data[j:j+n]==target[:n] for j in range(0,len(data),n))
        selected += bytes.fromhex(rec['model'])[:10]==target
    acc[a] = np.array([rec['correct']/128 for rec in group])
    local = np.array([r['supply']+rec['build']+rec['execute'] for r,rec in zip(old,group)])/1e6
    cost[a] = local+np.repeat(fixed,128)/128 if a in 'LGH' else local
    out[a] = dict(word=acc[a].mean(),exact=sum(rec['exact'] for rec in group),
                  selected=selected,survival=survival.tolist(),
                  expansions=np.mean([sum(rec['counts']) for rec in group]),
                  local_ms=local.mean(),charged_ms=cost[a].mean(),
                  full_ms=local.mean()+(fixed.mean() if a in 'LGH' else 0),
                  local_min_median_max=np.quantile(local,[0,.5,1]).tolist())
for a in 'PC':
    out['R327_'+a] = dict(word=np.mean([r[a]['correct']/128 for r in old]),
                           exact=sum(r[a]['exact'] for r in old))
if extended:
    tests = [('H02','B','C',.02),('H10','G','B',.01),('H09','G','B',-.01)]
else:
    tests = [('H06','H','L',.02),('H10','H','C',.01),('H09','H','C',-.01)]
for h,a,b,limit in tests:
    gap,ratio = [],[]
    for j in range(3):
        idx = np.random.default_rng((33001 if extended else 32901)+j).integers(128,size=(10000,128))+128*j
        gap.append(np.quantile((acc[a]-acc[b])[idx].mean(1),[.005,.995]).tolist())
        if h=='H09':
            ratio.append(np.quantile(cost[a][idx].mean(1)/cost[b][idx].mean(1),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in gap+ratio):
        if all(l>limit for l,u in gap) and all(u<1 for l,u in ratio):
            status = 'PASS'
        elif all(u<limit for l,u in gap) or (ratio and all(l>1 for l,u in ratio)):
            status = 'FAIL'
    out[h] = dict(status=status,gap=gap,ratio=ratio)
print(json.dumps(out,indent=2))
