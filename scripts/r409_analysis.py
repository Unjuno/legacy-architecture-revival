"""Conditional recovery, expected stratum totals and sampled transitions."""
import json
from pathlib import Path
import sys
import numpy as np


def report(data):
    assert len(data)==384
    v = {a:np.array([r[a] for r in data]) for a in ['A','T','R','C','best']}
    stats = dict(asked=sum(r['count']>1 for r in data),expected={a:x.sum().item() for a,x in v.items()})
    stats['strata'] = {k:{a:x[[r['reason']==k for r in data]].sum().item() for a,x in v.items()}
                       for k in sorted({r['reason'] for r in data})}
    for a in 'ATR':
        actual = np.array([r[a+'_actual'] for r in data])
        stats[a] = dict(actual=actual.sum(0).tolist(),wins=(actual>v['C'][:,None]).sum(0).tolist(),
                        losses=(actual<v['C'][:,None]).sum(0).tolist(),
                        median_sum_ns=sum(r[a+'_ns'] for r in data))
    ix = np.random.default_rng(409).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for a in 'CR':
        diff = v['A']-v[a]
        sample = diff.reshape(24,16).mean(1)[ix].mean((1,2))
        lo,hi = np.quantile(sample,[.0125,.9875])
        stats['A-'+a] = dict(delta=diff.mean(),lo=lo,hi=hi,
            status='UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'audit.jsonl').open() as src, (root/'summary.json').open('x') as dst:
        print(json.dumps(report(list(map(json.loads,src))),indent=2),file=dst)
