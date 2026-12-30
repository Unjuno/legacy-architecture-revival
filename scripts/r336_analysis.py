"""Paired comparisons and materialization diagnostics."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==768
setup = json.loads((root/'meta.json').read_text())['setup']/1e6
sizes = np.array([r['sizes'] for r in rows])
out = dict(setup_ms=setup,mean_sizes=sizes.mean(0).tolist(),
           expanded=int(sum(sizes[:,-1]>sizes[:,0])),
           changed_trace=sum(r['N']['trace']!=r['D']['trace'] for r in rows))
times,exact = {},{}
for a in 'NLED':
    group = [r[a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in group])
    t = times[a] = np.array([(r['common']+s['active']+s['execute'])/1e6+setup/256
                             for r,s in zip(rows,group)])
    delta = exact[a]-exact['N']
    out[a] = dict(exact=int(exact[a].sum()),word=np.mean([s['correct']/128 for s in group]),
                  gains_over_N=int(sum(delta>0)),losses_to_N=int(sum(delta<0)),
                  active_ms=np.mean([s['active'] for s in group])/1e6,
                  mean_ms=t.mean(),min_median_max_ms=np.quantile(t,[0,.5,1]).tolist())
delta = exact['D']-exact['L']
out['D_vs_L'] = dict(gained=int(sum(delta>0)),lost=int(sum(delta<0)),gap=delta.mean())
for name in ('H06','H09'):
    ci = []
    for j in range(3):
        idx = 256*j+np.random.default_rng(33601+j).integers(256,size=(10000,256))
        sample = delta[idx].mean(1) if name=='H06' else times['D'][idx].mean(1)/times['E'][idx].mean(1)
        ci.append(np.quantile(sample,[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in ci):
        if name=='H06':
            if all(l>.01 for l,u in ci):
                status = 'PASS'
            elif all(u<.01 for l,u in ci):
                status = 'FAIL'
        elif all(u<.95 for l,u in ci):
            status = 'PASS'
        elif all(l>.95 for l,u in ci):
            status = 'FAIL'
    out[name] = dict(status=status,intervals=ci)
print(json.dumps(out,indent=2))
