"""Stratified cost comparison including rejection tails."""
from pathlib import Path
from statistics import median
import sys
import json
import numpy as np


def analyze(rows):
    assert [(r['seed'],r['j']) for r in rows] == [(s,j) for s in range(7691,7694) for j in range(100)]
    ok = np.array([r['original']['panel'] is not None for r in rows])
    out = dict(index_ns=rows[0]['index_ns'])
    times = {}
    for name in ('original','capacity','rare'):
        t = np.array([median(r[name]['ns']) for r in rows])/1000
        assert all((r[name]['panel'] is not None)==v for r,v in zip(rows,ok))
        out[name] = dict(mean_us=t.mean(),median_us=np.median(t),range_us=[t.min(),t.max()],
                         success_us=t[ok].mean(),rejection_us=t[~ok].mean())
        times[name] = t
    a,b = times['rare'],times['original']
    rng = np.random.default_rng(770)
    ratios = []
    for _ in range(100):
        ix = (rng.integers(100,size=(100,3,100))+np.arange(3)[None,:,None]*100).reshape(100,300)
        ratios.extend(a[ix].sum(1)/b[ix].sum(1))
    lo,hi = np.quantile(ratios,[.025,.975])
    saving = b.mean()-a.mean()
    out.update(ratio=a.mean()/b.mean(),ci=[lo,hi],
               index_tasks=int(np.ceil(out['index_ns']/1000/saving)) if saving>0 else None,
               decision='PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    result = analyze(list(map(json.loads,Path(sys.argv[1]).read_text().splitlines())))
    print(result)
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(result,indent=2),file=f)
