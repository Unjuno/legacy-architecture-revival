"""Paired comparisons on pre-intervention eligibility and all tasks."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1536
setup = json.loads((root/'meta.json').read_text())['setup']/1e6


def trigger(trace):
    first = {}
    for j,(q,y) in enumerate(trace):
        if first.setdefault(q,y)!=y:
            return j+1
    return 49


slots = np.array([trigger(r['R']['trace']) for r in rows])
eligible = slots<48
out = dict(setup_ms=setup,eligible=eligible.reshape(3,-1).sum(1).tolist(),
           late=int(sum(slots==48)))
exact,times = {},{}
for a in 'DRTU':
    group = [r[a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in group])
    t = times[a] = np.array([(r['common']+s['active']+s['execute'])/1e6+setup/512
                             for r,s in zip(rows,group)])
    out[a] = dict(exact=int(exact[a].sum()),eligible_exact=int(exact[a][eligible].sum()),
                  word=np.mean([s['correct']/128 for s in group]),mean_ms=t.mean(),
                  min_median_max_ms=np.quantile(t,[0,.5,1]).tolist())
for r,j in zip(rows,slots):
    for a in 'TU':
        assert r[a]['trace'][:j]==r['R']['trace'][:j]
        if j>=48:
            assert r[a]['model']==r['R']['model']
for h,b,limit in [('H06','U',.05),('H02','R',.01),('H09','R',.01)]:
    delta = exact['T']-exact[b]
    gap,ratio = [],[]
    for j in range(3):
        group = np.arange(512*j,512*(j+1))
        if h=='H06':
            group = group[eligible[group]]
        if not len(group):
            break
        idx = np.random.default_rng(33801+j).choice(group,(10000,len(group)))
        gap.append(np.quantile(delta[idx].mean(1),[.005,.995]).tolist())
        if h=='H09':
            ratio.append(np.quantile(times['T'][idx].mean(1)/times[b][idx].mean(1),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if len(gap)==3 and all(l<u for l,u in gap+ratio):
        if all(l>limit for l,u in gap) and all(u<1.05 for l,u in ratio):
            status = 'PASS'
        elif all(u<limit for l,u in gap) or (ratio and all(l>1.05 for l,u in ratio)):
            status = 'FAIL'
    if h=='H06':
        delta = delta[eligible]
    out[h] = dict(status=status,gained=int(sum(delta>0)),lost=int(sum(delta<0)),
                  gap=delta.mean() if len(delta) else None,intervals=gap,ratios=ratio)
print(json.dumps(out,indent=2))
