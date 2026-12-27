"""Counterfactual cost from instrumented prefixes. Units in ms."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
setup = json.loads((root/'meta.json').read_text())['setup_ns']/128e6
serve = np.array([np.mean([t for s in r['steps'] for k in ('direct','compiled')
                          for t in s[k+'_eval']['times']])/16e6 for r in rows])
report = dict(setup_ms_per_task=setup,serve_us=serve.mean()*1000,arms={},blocks=[])
values = {}


def record(r,policy,k):
    steps = r['steps']
    j = 8
    if isinstance(policy,int):
        j = policy
    else:
        for i,s in enumerate(steps[:-1]):
            if s['gap'] is None or (s['gap']>=2 if policy=='gap' else s['gap']>8-i):
                j = i
                break
    s = steps[j]
    if policy=='certificate':
        assert s['direct']==steps[-1]['direct']
    cost = r['observe']+r['build']
    cost += sum(x['ask']+x['oracle']+x['update'] for x in steps[:j])
    if not isinstance(policy,int):
        cost += sum(x['select']+x['check'] for x in steps[:min(8,j+1)])
    if k=='compiled':
        cost += s['convert']
    elif isinstance(policy,int) or j==8:
        cost += s['select']
    return 40+j,s[k+'_eval']['correct']/128,cost/1e6,int(bytes.fromhex(s[k])==bytes(r['gold'][0]+[r['gold'][1]]))


for p in [*range(9),'gap','certificate']:
    for k in ('direct','compiled'):
        name = str(p+40 if isinstance(p,int) else p)+'_'+k
        count,acc,local,exact = np.array([record(r,p,k) for r in rows]).T
        totals = {f'{calls}_{delay}':setup+local+calls*serve+delay*count
                  for calls in (100,10000,1000000) for delay in (0,1)}
        report['arms'][name] = dict(answers=count.mean(),accuracy=acc.mean(),exact=int(exact.sum()),
            local_ms=[local.mean(),*np.quantile(local,[0,.5,1])],
            total_ms={key:v.mean() for key,v in totals.items()})
        values[name] = count,acc,totals['100_0']
base = values['48_direct']
gap = values['gap_direct']
diff = gap[1]-base[1]
report['better_worse_same'] = [int(sum(x)) for x in (diff>0,diff<0,diff==0)]
for j in range(3):
    seed = 30001+j
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))+128*j
    ix = np.vstack((np.arange(128)+128*j,ix))
    stats = dict(H02=(48-gap[0][ix]).mean(1),H06=100*diff[ix].mean(1),
                 cost=gap[2][ix].mean(1)/base[2][ix].mean(1))
    report['blocks'].append(dict(seed=seed,**{k:[v[0],*np.quantile(v[1:],[.005,.995])]
                                            for k,v in stats.items()}))
for k,cut in dict(H02=2,H06=-1,cost=.95).items():
    bounds = np.array([b[k][1:] for b in report['blocks']])
    if k=='cost':
        bounds,cut = -bounds[:,::-1],-cut
    lo,hi = bounds.T
    report[k] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(lo>=cut)
                 else 'FAIL' if all(hi<cut) else 'UNCERTAIN')
gates = [report[k] for k in ('H02','H06','cost')]
report['H09'] = 'FAIL' if 'FAIL' in gates else 'PASS' if gates==['PASS']*3 else 'UNCERTAIN'
print(json.dumps(report,indent=2))
