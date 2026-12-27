"""Rebuild decisions from independent scores and bootstrap whole allocations."""
from fractions import Fraction
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
base = np.array(json.loads(Path('results/r202/prior.json').read_text())['available'])+1
runs,scores,plans = [list(map(json.loads,(root/f'{k}.jsonl').open()))
                     for k in ('runs','scores','plans')]
assert len(plans)==15 and len(runs)==len(scores)==960
assert [r['key'] for r in runs]==[r['key'] for r in scores]


def feature(t):
    loops = sum(t[j]==j//2 for j in range(10))
    return 2*(loops%2)+bin(t[-1]).count('1')%2


def initial_cost(r):
    return r['scan_ns']+r['48']['extend_ns']


def intervals(seed,cal,records):
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    mass = np.array([r['mass'] for r in records])
    ordered = np.take_along_axis(ix,np.argsort(-mass[ix],axis=1,kind='stable'),axis=1)
    direct,extra,fixed = [np.array([r[k] for r in records]) for k in ('D','extra','H')]
    q = direct[ix].mean(1)+(extra-direct)[ordered[:,:96]].sum(1)/256
    px = np.random.default_rng(seed+900000000).choice(cal,size=(len(ix),16))
    rates = np.column_stack([(px==j).sum(1)+1 for j in range(4)])/base
    joint = np.broadcast_to(fixed,ix.shape).copy()
    for i,r in enumerate(records):
        if len(r['cells'])>1 and sum(r['correct']):
            values = rates[:,r['cells']]
            top = values==values.max(1,keepdims=True)
            joint[:,i] = top[:,r['correct'].index(1)]/top.sum(1)
    return [np.quantile(q-h,[.025,.975]).tolist() for h in
            (fixed[ix].mean(1),np.take_along_axis(joint,ix,axis=1).mean(1))]


report,rows,bounds = {},[],[]
budgets = dict(D=(0,0),H=(16,0),Q=(0,96),M=(8,48),V=(16,96))
for b in range(3):
    seed = 20501+b
    panel = runs[b*320:b*320+16]
    sl = slice(b*320+64,(b+1)*320)
    test = runs[sl]
    cal = [feature(r['48']['model']) for r in panel]
    batch = [dict(key=s['key'],mass=s['mass'],extra=s['56'],correct=s['exact48'],
                  cells=[feature(t) for t in r['48']['tied']]) for r,s in zip(test,scores[sl])]
    order = sorted(range(256),key=lambda i:-batch[i]['mass'])
    block = report[seed] = dict(common_ns=sum(map(initial_cost,test)))
    for name,(n,k) in budgets.items():
        plan, = [p for p in plans if p['block']==b and p['arm']==name]
        assert plan['selected']==order[:k] and plan['panel']==n and len(plan['indices'])==256
        ratios = [Fraction(cal[:n].count(j)+1,int(base[j])) for j in range(4)]
        for i,r in enumerate(batch):
            endpoint = '56' if i in order[:k] else '48'
            tied = test[i][endpoint]['tied']
            weights = [ratios[feature(t)] for t in tied]
            ids = [j for j,w in enumerate(weights) if w==max(weights)] if n else [0]
            assert ids==plan['indices'][i]
            correct = scores[sl][i]['exact'+endpoint]
            r[name] = sum(correct[j] for j in ids)/len(ids)
        delta = np.array([r[name]-r['D'] for r in batch])
        block[name] = dict(exact=sum(r[name] for r in batch),
                           wins=delta.clip(min=0).sum(),losses=(-delta).clip(min=0).sum(),
                           panel_ns=sum(map(initial_cost,panel[:n])),
                           extension_ns=sum(test[i]['56']['extend_ns'] for i in order[:k]),
                           policy_ns=plan['policy_ns'],responses=48*n+8*k)
    block['ci'],block['joint'] = intervals(seed,cal,batch)
    block['gain'] = (block['Q']['exact']-block['H']['exact'])/256
    bounds.append(block['ci'])
    rows.extend(batch)
report['decision'] = ('PASS' if all(.01<=l<h for l,h in bounds) else
                      'FAIL' if all(h<.01 for l,h in bounds) else 'UNCERTAIN')
with (root/'outcomes.jsonl').open('x') as out:
    for r in rows:
        print(json.dumps(r),file=out)
with (root/'audit.json').open('x') as out:
    json.dump(report,out,indent=2)
