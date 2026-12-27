"""R228 paired task intervals and descriptive totals."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==384
report = {}
for b,seed in enumerate(range(22801,22804)):
    group = rows[128*b:128*(b+1)]
    assert [r['key'] for r in group]==[seed*1000+i for i in range(128)]
    block = report[seed] = {}
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    outcomes, cost = {},{}
    for a in 'SRAL':
        raw = np.array([[t[a] for t in r['rounds']] for r in group])
        assert raw.shape==(128,3,5) and (raw[:,:,:4].sum(2)==raw[:,:,4]).all()
        med = np.median(raw,axis=1)
        cost[a] = med[:,4]
        outcomes[a] = np.array([r[a]['exact'] for r in group],int)
        block[a] = dict(exact=int(outcomes[a].sum()),correct=sum(r[a]['correct'] for r in group),
                        summed_ns=med.sum(0).tolist(),task_ns=np.percentile(cost[a],[0,50,100]).tolist())
    for x,y in ('SA','RA','AL'):
        d = outcomes[y]-outcomes[x]
        block[x+y] = [int((d==i).sum()) for i in (1,-1,0)]
    delta = outcomes['A']-outcomes['R']
    block['H06'] = [delta.mean(),*np.quantile(delta[ix].mean(1),[.025,.975])]
    ratio = cost['A'][ix].sum(1)/cost['R'][ix].sum(1)
    block['H02'] = [cost['A'].sum()/cost['R'].sum(),*np.quantile(ratio,[.025,.975])]
    print(seed,block['H06'],block['H02'],block['RA'],block['AL'])
for h in ('H02','H06'):
    bounds = [report[s][h][1:] for s in range(22801,22804)]
    if h=='H02':
        bounds = [(-hi,-lo) for lo,hi in bounds]
    target = -1.10 if h=='H02' else .05
    report[h] = ('UNCERTAIN' if any(lo==hi for lo,hi in bounds) else
                 'PASS' if all(lo>=target for lo,hi in bounds) else
                 'FAIL' if all(hi<target for lo,hi in bounds) else 'UNCERTAIN')
    print(h,report[h])
for a in 'SRAL':
    arms = [report[s][a] for s in range(22801,22804)]
    print(a,[x['exact'] for x in arms],sum(x['correct'] for x in arms)/38400,
          np.sum([x['summed_ns'] for x in arms],axis=0)/384e6)
with (root/'summary.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
