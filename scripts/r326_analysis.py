"""Matched comparison including shared suppliers and historical fit charges."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
hist = json.loads(Path('results/r181/meta.json').read_text())
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==192
rng = np.random.default_rng(326)
idx = (rng.integers(64,size=(10000,3,64))+64*np.arange(3)[None,:,None]).reshape(10000,-1)
out = {}
for s in 'FA':
    report = out[s] = {}
    acc,cost = {},{}
    for a in 'CDGU':
        data = []
        for i,r in enumerate(rows):
            j = i//64
            rec = r[s][a]
            local = r[s]['supply']+rec['build']+rec['execute']
            setup = meta['setup'] if s=='A' or a=='C' else 0
            offline = 0
            if a in 'DG':
                setup += meta['load'][j]
                offline = hist['data_ns']+hist['fits'][str(18101+j)]['ns']
            data.append([rec['correct']/128,rec['exact'],r[s]['supply'],rec['build'],
                         rec['execute'],local,setup,offline])
        acc[a],exact,supply,build,execute,local,setup,offline = np.array(data).T
        cost[a] = (local+(setup+offline)/64)/1e6
        report[a] = dict(word=acc[a].mean(),exact=int(exact.sum()),
                         blocks=acc[a].reshape(3,64).mean(1).tolist(),
                         supply_ms=supply.mean()/1e6,build_ms=build.mean()/1e6,
                         execute_ms=execute.mean()/1e6,local_ms=local.mean()/1e6,
                         full_ms=(local+setup+offline).mean()/1e6,
                         charged_ms=cost[a].mean(),range_median=np.quantile(cost[a],[0,.5,1]).tolist())
    for h,a,b,threshold in [('H08','D','C',-.01),('H10','G','U',.01),('H09','G','C',-.01)]:
        lo,hi = np.quantile((acc[a]-acc[b])[idx].mean(1),[.005,.995])
        t,u = np.quantile(cost[a][idx].mean(1)/cost[b][idx].mean(1),[.005,.995])
        decision = 'UNCERTAIN'
        if lo<hi and (h!='H09' or t<u):
            if lo>threshold and (h!='H09' or u<1):
                decision = 'PASS'
            elif hi<threshold or (h=='H09' and t>1):
                decision = 'FAIL'
        report[h] = dict(gap=[lo,hi],ratio=[t,u],decision=decision)
print(json.dumps(out,indent=2))
