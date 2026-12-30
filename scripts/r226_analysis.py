"""Independent joint partition refinement and paired R226 analysis."""
import json
from pathlib import Path
import sys

import numpy as np


def equivalent(gold,raw):
    edges = gold[0]+[v+5 for v in raw[:10]]
    labels = [(mask>>i)&1 for mask in (gold[1],raw[10]) for i in range(5)]
    for _ in range(10):
        sig = [(labels[i],labels[edges[2*i]],labels[edges[2*i+1]]) for i in range(10)]
        labels = [sig.index(x) for x in sig]
    return labels[0]==labels[5]


root = Path(sys.argv[1])
with np.load('results/r181/train.npz') as train:
    seen = set(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r222/tasks.jsonl')))
summary = {}
for seed in range(22601,22604):
    tasks = json.loads((root/f'{seed}.json').read_text())['tasks']
    block = summary[seed] = {}
    rows = {a:list(map(json.loads,(root/f'{seed}{a}.jsonl').open())) for a in 'BVDGU'}
    assert len(tasks)==128 and all(len(rs)==128 for rs in rows.values())
    for i,g in enumerate(tasks):
        assert tuple(g[0]) not in seen
        seen.add(tuple(g[0]))
        assert rows['B'][i]['digest']==rows['V'][i]['digest']
        for a,rs in rows.items():
            r = rs[i]
            assert r['key']==seed*1000+i and r['trace']==rows['B'][i]['trace']
            assert equivalent(g,r['model'])==r['exact']==(r['rank']==0)
            assert sum(r[k+'_ns'] for k in ('acquire','build','validate','serve'))==r['total_ns']
    for a,rs in rows.items():
        meta = json.loads((root/f'{seed}{a}.meta').read_text())
        t = np.array([r['total_ns'] for r in rs])
        block[a] = dict(exact=sum(r['exact'] for r in rs),hits=sum(r['rank']>=0 for r in rs),
                        accuracy=sum(r['correct'] for r in rs)/12800,
                        ns=np.percentile(t,[0,50,100]).tolist(),sum_ns=int(t.sum()),
                        cold_ns=int(t.sum())+meta['setup_ns'],peak_KiB=meta['peak_KiB'])
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    b,v = [np.array([r['total_ns'] for r in rows[a]]) for a in 'BV']
    d = np.array([int(g['exact'])-int(u['exact']) for g,u in zip(rows['G'],rows['U'])])
    block['wins_losses_ties'] = [int((d==i).sum()) for i in (1,-1,0)]
    block['H02'] = [v.sum()/b.sum(),*np.quantile(v[ix].sum(1)/b[ix].sum(1),[.025,.975])]
    block['H10'] = [d.mean(),*np.quantile(d[ix].mean(1),[.025,.975])]
    print(seed,block['H02'],block['H10'])
for h in ('H02','H10'):
    bounds = [r[h][1:] for r in summary.values() if isinstance(r,dict)]
    if h=='H02':
        bounds = [(1-hi,1-lo) for lo,hi in bounds]
    target = .10 if h=='H02' else .05
    summary[h] = ('UNCERTAIN' if any(lo==hi for lo,hi in bounds) else
                  'PASS' if all(lo>=target for lo,hi in bounds) else
                  'FAIL' if all(hi<target for lo,hi in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as fh:
    print(json.dumps(summary,indent=2),file=fh)
