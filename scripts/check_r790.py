"""Estimate horizon-specific savings, clustered by graph seed."""
from statistics import median
from pathlib import Path
import numpy as np
import json
import sys


def analyze(rows,n):
    group = sorted((r for r in rows if r['n']==n),key=lambda r:(r['seed'],r['kind']))
    assert [(r['seed'],r['kind']) for r in group]==[
        (s,k) for s in range(79001,79017) for k in ('copies','dense')]
    for r in group:
        assert len(r['counts'])==n
        for arm,calls in [('fixed',45),('adaptive',31)]:
            assert len(r[arm])==5 and all(t['calls']==calls for t in r[arm])

    def times(arm,key):
        return np.array([median(t[key] for t in r[arm]) for r in group]).reshape(16,2)/1e6

    a,b = times('adaptive','total'),times('fixed','total')
    change = times('adaptive','build')-times('fixed','build')
    ix = np.random.default_rng(790).integers(16,size=(10000,16))
    lo,hi = np.quantile(a[ix].sum((1,2))/b[ix].sum((1,2)),[.0125,.9875])
    return dict(fixed=b.mean(),adaptive=a.mean(),ratio=a.mean()/b.mean(),ci=[lo,hi],
                fixed_median=np.median(b),adaptive_median=np.median(a),
                range_ms=[[b.min(),b.max()],[a.min(),a.max()]],
                by_graph=(a.mean(0)/b.mean(0)).tolist(),
                frozen_ratio=1+change.mean()/b.mean(),
                frozen_by_graph=(1+change.mean(0)/b.mean(0)).tolist(),
                status='PASS' if hi<=.98 else 'FAIL' if lo>.98 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    data = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    report = {n:analyze(data,n) for n in [1,16]}
    print(json.dumps(report))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
