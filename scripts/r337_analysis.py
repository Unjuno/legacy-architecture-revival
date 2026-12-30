"""Paired query-policy contrasts and repeat diagnostics."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1152
setup = json.loads((root/'meta.json').read_text())['setup']/1e6
out = dict(setup_ms=setup)
times,exact = {},{}
for a in 'DRP':
    group = [r[a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in group])
    t = times[a] = np.array([(r['common']+s['active']+s['execute'])/1e6+setup/384
                            for r,s in zip(rows,group)])
    repeats = [48-len(dict(s['trace'])) for s in group]
    conflicts = [len(set(map(tuple,s['trace'])))-len(dict(s['trace'])) for s in group]
    out[a] = dict(exact=int(exact[a].sum()),blocks=exact[a].reshape(3,384).sum(1).tolist(),
                  word=np.mean([s['correct']/128 for s in group]),repeats=sum(repeats),
                  affected=sum(x>0 for x in repeats),conflicts=sum(conflicts),
                  mean_ms=t.mean(),min_median_max_ms=np.quantile(t,[0,.5,1]).tolist())
for name,b in [('H06','D'),('H03','P'),('H09','D')]:
    delta = exact['R']-exact[b]
    gap,ratio = [],[]
    for j in range(3):
        idx = 384*j+np.random.default_rng(33701+j).integers(384,size=(10000,384))
        gap.append(np.quantile(delta[idx].mean(1),[.005,.995]).tolist())
        if name=='H09':
            ratio.append(np.quantile(times['R'][idx].mean(1)/times[b][idx].mean(1),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in gap+ratio):
        if all(l>.01 for l,u in gap) and all(u<1.05 for l,u in ratio):
            status = 'PASS'
        elif all(u<.01 for l,u in gap) or (ratio and all(l>1.05 for l,u in ratio)):
            status = 'FAIL'
    out[name] = dict(status=status,gained=int(sum(delta>0)),lost=int(sum(delta<0)),
                     gap=delta.mean(),intervals=gap,ratios=ratio)
print(json.dumps(out,indent=2))
