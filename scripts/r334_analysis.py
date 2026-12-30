"""Paired task comparisons conditional on measured index setup."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1536
setup = json.loads((root/'meta.json').read_text())['setup']/1e6
out = dict(setup_ms=setup,changed_question=sum(r['RF']['trace']!=r['TF']['trace'] for r in rows))
exact,times = {},{}
for a in ('RF','RA','TF','TA','N'):
    group = [r[a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in group])
    components = {k:np.array([s[k] for s in group])/1e6 for k in ('observe','scan','active','execute')}
    local = sum(components.values())
    times[a] = local+setup/512
    out[a] = dict(exact=int(exact[a].sum()),blocks=exact[a].reshape(3,512).sum(1).tolist(),
                  word=np.mean([s['correct']/128 for s in group]),
                  components_ms={k:v.mean() for k,v in components.items()},
                  single_ms=local.mean()+setup,charged_ms=times[a].mean(),
                  min_median_max_ms=np.quantile(times[a],[0,.5,1]).tolist())
for h,a,b,limit in [('H06','TF','RF',.02),('H02','TA','TF',.01),
                    ('H09','TF','RF',.02),('random','RA','RF',None),('adaptive','N','TF',None)]:
    d = exact[a]-exact[b]
    out[h] = dict(gained=int(sum(d>0)),lost=int(sum(d<0)),gap=d.mean(),
                  changed=sum(r[a]['model']!=r[b]['model'] for r in rows))
    if limit is None:
        continue
    gap,ratio = [],[]
    for j in range(3):
        idx = 512*j+np.random.default_rng(33401+j).integers(512,size=(10000,512))
        gap.append(np.quantile(d[idx].mean(1),[.005,.995]).tolist())
        if h=='H09':
            ratio.append(np.quantile(times[a][idx].mean(1)/times[b][idx].mean(1),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in gap+ratio):
        if all(l>limit for l,u in gap) and all(u<1.10 for l,u in ratio):
            status = 'PASS'
        elif all(u<limit for l,u in gap) or (ratio and all(l>1.10 for l,u in ratio)):
            status = 'FAIL'
    out[h].update(status=status,intervals=gap,ratios=ratio)
print(json.dumps(out,indent=2))
