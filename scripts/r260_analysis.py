"""Independent label, ranking and paired inference checks for R260."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from r251_exact import count, run

root = Path(sys.argv[1])
rows = list(map(json.loads,open(root/'runs.jsonl')))
assert [r['key'] for r in rows]==[1000*s+i for s in range(26001,26004) for i in range(64)]
assert len({tuple(r['gold'][0]) for r in rows})==192
setup = json.loads((root/'meta.json').read_text())['setup_ns']/1e6
report = dict(setup_ms=setup)
for r in rows:
    target = bytes(r['gold'][0]+[r['gold'][1]])
    assert r['early']['trace'][:48]==r['late']['trace'][:48]
    for arm in ('late','early'):
        x = r[arm]
        rng = random.Random(r['key'])
        samples = [(bin(q+1)[3:],y) for q,y in x['trace']]
        assert len(samples)==52 and len(bytes.fromhex(x['pool']))==3072
        assert all(run(target,w)^int(rng.random()<.05)==y for w,y in samples)
        final = bytes.fromhex(x['final'])
        assert len(final)==192
        ranks = []
        for i in range(0,192,12):
            t = final[i+1:i+12]
            errors = [run(t,w)!=y for w,y in samples]
            assert sum(errors)==final[i]
            ranks.append((sum(errors),sum(errors[:48]),sum(errors[:40])))
        assert ranks==sorted(ranks)
        table = bytes.fromhex(x['table'])
        assert count(table,target,70)==x['hits'] and (target==table)==x['exact']
        assert sum(x['ns'])==x['total_ns']
    if r['early']['trace']==r['late']['trace']:
        assert r['early']['table']==r['late']['table']

def values(arm):
    data = [r[arm] for r in rows]
    ms = np.array([x['total_ns'] for x in data])/1e6
    acc = np.array([x['hits']/2**70 for x in data])
    report[arm] = dict(accuracy=acc.mean(),exact=sum(x['exact'] for x in data),
        fallbacks=sum(x['fallback'] for x in data),mean_ms=ms.mean(),
        min_median_max_ms=np.quantile(ms,[0,.5,1]).tolist(),
        stages_ms=(np.mean([x['ns'] for x in data],0)/1e6).tolist(),
        audit_ms=np.mean([x['audit_ns'] for x in data])/1e6,
        cold_ms=ms.mean()+setup,amortized_ms=ms.mean()+setup/192)
    return acc,ms+setup/192

a,t = values('early')
b,u = values('late')
delta = np.array([(r['early']['hits']-r['late']['hits'])/2**70*100 for r in rows])
idx = np.random.default_rng(260).integers(64,size=(10000,3,64))
idx = (idx+64*np.arange(3)[None,:,None]).reshape(10000,192)
for name,point,draws in [('gain_pp',delta.mean(),delta[idx].mean(1)),
                        ('time_ratio',t.mean()/u.mean(),t[idx].mean(1)/u[idx].mean(1))]:
    lo,hi = np.quantile(draws,[.0125,.9875])
    good,bad = (lo>=.5,hi<.5) if name=='gain_pp' else (hi<=1,lo>1)
    status = 'UNCERTAIN' if lo==hi else 'PASS' if good else 'FAIL' if bad else 'UNCERTAIN'
    report[name] = dict(point=point,ci=[lo,hi],decision=status)
report.update(by_seed_pp=delta.reshape(3,64).mean(1).tolist(),
              wins_ties_losses=[int(sum(np.sign(delta)==s)) for s in (1,0,-1)],
              changed={k:sum(r['early'][k]!=r['late'][k] for r in rows)
                       for k in ('trace','table','final')})
report["diagnostic_oracle_gain_pp"] = np.maximum(delta,0).mean()
print(json.dumps(report,indent=2))
