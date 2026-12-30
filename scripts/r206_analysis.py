"""Evaluate fixed answer budgets with allocation recomputed per resample."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns

import numpy as np

root = Path(sys.argv[1])
runs, scores = [list(map(json.loads,(root/f'{name}.jsonl').read_text().splitlines()))
                for name in ('runs','scores')]
assert len(runs)==len(scores)==960
assert [r['key'] for r in runs]==[r['key'] for r in scores]
blocks = []
for i in range(3):
    seed = 20601+i
    sl = slice(i*320+64,(i+1)*320)
    rows = runs[sl]
    gold = scores[sl]
    assert [r['key'] for r in rows]==list(range(seed*1000+64,seed*1000+320))
    start = perf_counter_ns()
    weights = np.array([19**(12-j) if j<=12 else 0 for j in range(49)],np.int64)
    loss = np.array([r['48']['loss'] for r in rows])
    mass = weights[loss-loss.min(1,keepdims=True)].sum(1)-weights[0]
    q = np.argsort(-mass,kind='stable')[:96]
    rank_ns = perf_counter_ns()-start
    start = perf_counter_ns()
    rand = np.random.default_rng(seed+500000).choice(256,96,replace=False)
    draw_ns = perf_counter_ns()-start
    assert mass.tolist()==[r['mass'] for r in gold]
    assert q.tolist()==sorted(range(256),key=lambda j:-gold[j]['mass'])[:96]
    d,e,a = [np.array([r[k] for r in gold]) for k in ('48','51','56')]
    cost = np.array([r['56']['extend_ns'] for r in rows])
    base = sum(r['scan_ns']+r['48']['extend_ns'] for r in rows)
    arms = {}

    def add(name, outcome, extra, fraction=1):
        arms[name] = dict(correct=float(d.sum()+fraction*(outcome-d).sum()),
                          gains=float(fraction*(outcome>d).sum()),
                          losses=float(fraction*(outcome<d).sum()),
                          construction_s=float(base+extra)/1e9)

    add('D',d,0)
    add('E',e,sum(r['51']['extend_ns'] for r in rows))
    add('A',a,cost.sum())
    add('R',a,cost.sum()*.375,.375)
    for name,ids,ns in [('Q',q,rank_ns),('draw',rand,draw_ns)]:
        y = d.copy()
        y[ids] = a[ids]
        add(name,y,cost[ids].sum()+ns)
        arms[name]['selection_ns'] = ns
        arms[name]['keys'] = [rows[j]['key'] for j in ids]
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    order = np.take_along_axis(ix,np.argsort(-mass[ix],axis=1,kind='stable'),axis=1)
    gain = (a-d)[order[:,:96]].sum(1)/256
    ci = [np.quantile(gain-control,[.0125,.9875]).tolist()
          for control in (.375*(a-d)[ix].mean(1),(e-d)[ix].mean(1))]
    outside = np.setdiff1d(np.arange(256),q)
    def changes(x,y,ids):
        return [int((y[ids]>x[ids]).sum()),int((y[ids]<x[ids]).sum())]
    blocks.append(dict(seed=seed,arms=arms,ci_QR_QE=ci,
                       missing=sum(not r['included'] for r in gold),
                       outside_D_E=changes(d,e,outside),inside_E_A=changes(e,a,q)))
bounds = np.array([b['ci_QR_QE'] for b in blocks])
lo,hi = bounds[:,:,0],bounds[:,:,1]
decision = ('PASS' if ((lo>=.01)&(hi>lo)).all() else
            'FAIL' if (hi<.01).all(axis=0).any() else 'UNCERTAIN')
totals = {k:{f:sum(b['arms'][k][f] for b in blocks)
             for f in ('correct','gains','losses','construction_s')} for k in arms}
with (root/'summary.json').open('x') as out:
    json.dump(dict(decision=decision,totals=totals,blocks=blocks),out,indent=2)
print(decision,totals)
for b in blocks:
    print({k:v for k,v in b.items() if k!='arms'})
