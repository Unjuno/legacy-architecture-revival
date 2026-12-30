"""Independent label, ranking and paired inference checks for R261."""
import json
import math
from pathlib import Path
import random
import sys
import numpy as np
import scipy
from scipy.stats import beta
from r251_exact import count, run

root = Path(sys.argv[1])
rows = list(map(json.loads,open(root/'runs.jsonl')))
assert [r['key'] for r in rows]==[1000*s+i for s in range(26101,26104) for i in range(256)]
assert len({tuple(r['gold'][0]) for r in rows})==768
setup = json.loads((root/'meta.json').read_text())['setup_ns']/1e6
report = dict(setup_ms=setup)
for r in rows:
    target = bytes(r['gold'][0]+[r['gold'][1]])
    assert r['short']['trace']==r['full']['trace']
    for arm in ('full','short'):
        x = r[arm]
        rng = random.Random(r['key'])
        samples = [(bin(q+1)[3:],y) for q,y in x['trace']]
        assert len(samples)==52 and len(bytes.fromhex(r['full']['pool']))==3072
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
    if r['short']['final']==r['full']['final']:
        assert r['short']['table']==r['full']['table']

def values(arm):
    data = [r[arm] for r in rows]
    ms = np.array([x['total_ns'] for x in data])/1e6
    acc = np.array([x['hits']/2**70 for x in data])
    report[arm] = dict(accuracy=acc.mean(),exact=sum(x['exact'] for x in data),
        fallbacks=sum(x['fallback'] for x in data),mean_ms=ms.mean(),
        min_median_max_ms=np.quantile(ms,[0,.5,1]).tolist(),
        stages_ms=(np.mean([x['ns'] for x in data],0)/1e6).tolist(),
        audit_ms=np.mean([x['audit_ns'] for x in data])/1e6,
        cold_ms=ms.mean()+setup,amortized_ms=ms.mean()+setup/768)
    return acc,ms+setup/768

a,t = values('short')
b,u = values('full')
delta = np.array([(r['short']['hits']-r['full']['hits'])/2**70*100 for r in rows])
idx = np.random.default_rng(261).integers(256,size=(10000,3,256))
idx = (idx+256*np.arange(3)[None,:,None]).reshape(10000,768)
losses = int(sum(delta<0))
upper = float(beta.ppf(.9875,losses+1,len(rows)-losses)) if losses<len(rows) else 1.
report.update(loss_probability_upper=upper,scipy=scipy.__version__)
for name,point,draws in [('gain_pp',delta.mean(),delta[idx].mean(1)),
                        ('time_ratio',t.mean()/u.mean(),t[idx].mean(1)/u[idx].mean(1))]:
    lo,hi = np.quantile(draws,[.0125,.9875])
    good,bad = (lo>=-1 and upper<=.01,hi< -1) if name=='gain_pp' else (hi<=.75,lo>.75)
    status = 'PASS' if good else 'FAIL' if bad else 'UNCERTAIN'
    report[name] = dict(point=point,ci=[lo,hi],decision=status)
report.update(by_seed_pp=delta.reshape(3,256).mean(1).tolist(),
              wins_ties_losses=[int(sum(np.sign(delta)==s)) for s in (1,0,-1)],
              changed={k:sum(r['short'][k]!=r['full'][k] for r in rows)
                       for k in ('trace','table','final')})
report['differences'] = [dict(key=r['key'],pp=d,short_exact=r['short']['exact'],
                              full_exact=r['full']['exact']) for r,d in zip(rows,delta)
                         if r['short']['table']!=r['full']['table']]

def retained(row,arm):
    raw = bytes.fromhex(row[arm]['final'])
    target = bytes(row['gold'][0]+[row['gold'][1]])
    return target in [raw[i+1:i+12] for i in range(0,len(raw),12)]


report['target_top16'] = {arm:sum(retained(r,arm) for r in rows)
                          for arm in ('short','full')}
report['target_exits'] = [r['key'] for r in rows if retained(r,'full') and not retained(r,'short')]
report['target_entries'] = [r['key'] for r in rows if not retained(r,'full') and retained(r,'short')]
gap = .75*report['full']['mean_ms']-report['short']['mean_ms']
report['estimated_builds_for_25pct_saving'] = math.ceil(.25*setup/gap) if gap>0 else None
print(json.dumps(report,indent=2))
