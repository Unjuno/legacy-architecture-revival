"""Paired decisions and modeled nanosecond ledgers."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
arms = 'FCAD'
results = dict(blocks=[],arms={})
all_costs = []
for j in range(3):
    seed = 29101+j
    fit = meta['fits'][str(seed)]
    group = rows[128*j:128*j+128]
    costs = []
    exact = []
    for r in group:
        ledger = []
        exact.append([int(r['arms'][a]['exact']) for a in arms])
        for a in arms:
            item = r['arms'][a]
            local = r['acquire']+item['forward']+item['decode']+item['check']
            fixed = meta['reader']
            if a!='D':
                local += r['scan']
                fixed += meta['catalogue']
            if a in 'AD':
                fixed += sum(fit.values())
            serve = np.mean(item['serve'])
            ledger.append([local,serve,fixed,local+fixed+100*serve,
                           local+fixed/128+100*serve,local+fixed/128+10000*serve])
        costs.append(ledger)
    all_costs.extend(costs)
    x = np.column_stack((exact,np.array(costs)[:,:,-2]))
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    f,c,a,d,tf,tc,ta,td = np.vstack((x.mean(0),x[ix].mean(1))).T
    block = dict(seed=seed)
    for name,v in zip(['H06','H08','time'],[(a-c)*100,(d-c)*100,td/tc]):
        block[name] = [v[0],*np.quantile(v[1:],[.00625,.99375])]
    results['blocks'].append(block)

for k,target in [('H06',5),('H08',-1),('time',.9)]:
    bounds = np.array([b[k][1:] for b in results['blocks']])
    if k=='time':
        bounds,target = -bounds[:,::-1],-target
    lo,hi = bounds.T
    results[k] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(lo>=target)
                  else 'FAIL' if all(hi<target) else 'UNCERTAIN')
gates = [results['H08'],results['time']]
results['H09'] = 'FAIL' if 'FAIL' in gates else 'PASS' if gates==['PASS']*2 else 'UNCERTAIN'
for i,a in enumerate(arms):
    items = [r['arms'][a] for r in rows]
    diff = [int(t['exact'])-int(r['arms']['C']['exact']) for t,r in zip(items,rows)]
    data = np.array(all_costs)[:,i,:]/1e6
    names = ['local','stream','fixed','one_100','shared_100','shared_10000']
    results['arms'][a] = dict(exact=sum(t['exact'] for t in items),
        accuracy=np.mean([t['correct'] for t in items])/1024,
        gain_loss_tie=[diff.count(n) for n in (1,-1,0)],
        mean_ms=dict(zip(names,data.mean(0))),
        min_median_max_ms=dict(zip(names,np.quantile(data,[0,.5,1],axis=0).T.tolist())))
print(json.dumps(results,indent=2))
