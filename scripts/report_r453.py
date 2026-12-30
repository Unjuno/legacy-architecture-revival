"""Crossed L minus S work. No conversion to latency or money."""
import json
from pathlib import Path
from statistics import NormalDist
import sys
import numpy as np
from r440 import inputs

root = Path(sys.argv[1])
assets = (45001,45005,45009)
runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(runs)==18
records = {(s,f,a):v for s,f,a,*v in runs}
z = NormalDist().inv_cdf(1-.05/36)
cells,swaps = [],[]
for block,seed in enumerate((45201,45217,45233)):
    x,tape = (np.concatenate(parts) for parts in zip(*(inputs(seed+i) for i in range(16))))
    low = x[:,0]<=3
    truth = tape.sum(axis=1)>=2
    with np.load(f'results/r452/{seed}.npz') as f:
        base = {k:f[k] for k in f.files if k[0] in 'SL'}
    work = {}
    for asset in assets:
        diag = asset==assets[block]
        if diag:
            data = base
        else:
            with np.load(root/f'{seed}-{asset}.npz') as f:
                data = {k:f[k] for k in f.files}
            for key in ('Strace','Sexpected'):
                full = base[key].copy()
                full[low] = data[key]
                data[key] = full
        for a in 'SL':
            row = records[seed,asset,a]
            assert row[2]==0
            if diag:
                assert row[-1]==base[a+'digest'].item()
            n,r,y = data[a+'trace'].T
            assert np.array_equal(y,truth)
            assert np.all((r>0)&(r<=n)&(n<=80))
            for start in range(0,len(n),80000):
                sl = slice(start,start+80000)
                pos = np.sum(tape[sl]*(np.arange(80)<n[sl,None]),axis=1)
                assert np.all(np.where(y[sl],pos>=2,n[sl]-pos>=79))
            work[asset,a] = dict(expected=data[a+'expected'],actual=n+x[:,2]*r/10)
    for asset in assets:
        for other in assets:
            row = dict(seed=seed,large=asset,specialist=other)
            for name in ('expected','actual'):
                diff = work[asset,'L'][name]-work[other,'S'][name]
                row[name] = diff.mean()
                if asset!=other:
                    continue
                radius = z*diff.std(ddof=1)/np.sqrt(len(diff))
                cells.append(dict(seed=seed,asset=asset,metric=name,
                                  mean=diff.mean(),ci=[diff.mean()-radius,diff.mean()+radius],
                                  low_count=int(low.sum()),low=diff[low].mean(),
                                  high=diff[~low].mean(),low_contribution=diff[low].sum()/len(diff)))
            swaps.append(row)
report = dict(z=z,cells=cells,swaps=swaps)
for name in ('expected','actual'):
    oriented = [c['ci'] if c['asset']!=45005 else [-c['ci'][1],-c['ci'][0]]
                for c in cells if c['metric']==name]
    assert len(oriented)==9
    report[name] = ('PASS' if all(lo>0 for lo,hi in oriented) else
                    'FAIL' if any(hi<=0 for lo,hi in oriented) else 'UNCERTAIN')
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
