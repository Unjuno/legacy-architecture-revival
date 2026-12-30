"""Paired task intervals conditional on fit, data and index setup."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==768
meta = json.loads((root/'meta.json').read_text())
setup = meta['setup']/1e6
training = np.array([s['data']+s['prep']+s['fit'] for s in meta['fits']])/1e6
out = dict(index_ms=setup,training_ms=training.tolist())
exact,times = {},{}
for a in 'LSBHQD':
    group = [r[a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in group])
    local = np.array([(r['common']+s['rank']+s['select']+s['execute'])/1e6
                      for r,s in zip(rows,group)])
    fixed = setup+(np.repeat(training,256) if a in 'LH' else 0)
    t = times[a] = local+fixed/256
    rounds = {'D':13,'Q':4}.get(a,2)
    out[a] = dict(rounds=rounds,delay1_ms=t.mean()+rounds,delay5_ms=t.mean()+5*rounds,
                  exact=int(exact[a].sum()),blocks=exact[a].reshape(3,256).sum(1).tolist(),
                  word=np.mean([s['correct']/128 for s in group]),warm_ms=local.mean(),
                  single_ms=(local+fixed).mean(),charged_ms=t.mean(),
                  min_median_max_ms=np.quantile(t,[0,.5,1]).tolist())
for h,a,b,limit in [('H06','B','L',.02),('H10','H','B',.01),('H09','Q','D',-.01)]:
    delta = exact[a]-exact[b]
    gap,ratio = [],[]
    for j in range(3):
        idx = 256*j+np.random.default_rng(34001+j).integers(256,size=(10000,256))
        gap.append(np.quantile(delta[idx].mean(1),[.005,.995]).tolist())
        if h=='H09':
            ratio.append(np.quantile((times[a][idx].mean(1)+20)/(times[b][idx].mean(1)+65),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in gap+ratio):
        if all(l>limit for l,u in gap) and all(u<.5 for l,u in ratio):
            status = 'PASS'
        elif all(u<limit for l,u in gap) or (ratio and all(l>.5 for l,u in ratio)):
            status = 'FAIL'
    out[h] = dict(status=status,gained=int(sum(delta>0)),lost=int(sum(delta<0)),
                  gap=delta.mean(),intervals=gap,ratios=ratio,
                  changed=sum(r[a]['trace']!=r[b]['trace'] for r in rows))
print(json.dumps(out,indent=2))
