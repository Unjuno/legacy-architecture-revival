"""Audit R227 traces and compute paired conditional intervals."""
import json
from pathlib import Path
import random
import sys

import numpy as np

root = Path(sys.argv[1])
old = Path('results/r226')
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==384


def accept(gold,q):
    t,mask = gold
    s = 0
    for bit in bin(q+1)[3:]:
        s = t[2*s+int(bit)]
    return (mask>>s)&1


def changes(x,y):
    return [int(((y-x)==i).sum()) for i in (1,-1,0)]


summary = {}
for b,seed in enumerate(range(22601,22604)):
    tasks = json.loads((old/f'{seed}.json').read_text())['tasks']
    refs = list(map(json.loads,(old/f'{seed}B.jsonl').open()))
    group = rows[128*b:128*(b+1)]
    for gold,ref,row in zip(tasks,refs,group,strict=True):
        assert row['key']==ref['key']
        rng = random.Random(row['key'])
        flips = [int(rng.random()<.05) for _ in range(48)]
        for a in 'AR':
            rec = row[a]
            assert len(rec['trace'])==8
            for (q,y),z in zip(ref['trace']+rec['trace'],flips,strict=True):
                assert 0<=q<511 and y==accept(gold,q)^z
            assert rec['exact']==(rec['model']==gold[0]+[gold[1]])==(rec['k']==ref['rank'])
    block = summary[seed] = {}
    draws = np.random.default_rng(seed).integers(128,size=(10000,128))
    base = np.array([r['exact'] for r in refs],int)
    block['stop'] = int(base.sum())
    outcomes = {}
    for a in 'AR':
        rs = [r[a] for r in group]
        y = outcomes[a] = np.array([r['exact'] for r in rs],int)
        block[a] = dict(exact=int(y.sum()),vs_stop=changes(base,y),
                        correct=sum(r['correct'] for r in rs),
                        mean_ns={k:np.mean([r[k] for r in rs]) for k in ('prepare_ns','extend_ns','serve_ns')})
    block['A_vs_R'] = changes(outcomes['R'],outcomes['A'])
    delta = outcomes['A']-outcomes['R']
    block['H06'] = [delta.mean(),*np.quantile(delta[draws].mean(1),[.025,.975])]
    raw = np.array([[[p[a] for a in 'BV'] for p in r['rounds']] for r in group])
    assert raw.shape==(128,5,2) and raw.min()>0
    med = np.median(raw,axis=1)
    block['task_ns'] = np.percentile(med,[0,50,100],axis=0).tolist()
    block['sum_ns'] = med.sum(0).tolist()
    btime,vtime = med[draws].sum(1).T
    block['H02'] = [med[:,1].sum()/med[:,0].sum(),*np.quantile(vtime/btime,[.025,.975])]
    print(seed,block)
for h in ('H02','H06'):
    bounds = [summary[s][h][1:] for s in range(22601,22604)]
    if h=='H02':
        bounds = [(1-hi,1-lo) for lo,hi in bounds]
    target = .10 if h=='H02' else .05
    summary[h] = ('UNCERTAIN' if any(lo==hi for lo,hi in bounds) else
                  'PASS' if all(lo>=target for lo,hi in bounds) else
                  'FAIL' if all(hi<target for lo,hi in bounds) else 'UNCERTAIN')
    print(h,summary[h])
with (root/'summary.json').open('x') as fh:
    print(json.dumps(summary,indent=2),file=fh)
