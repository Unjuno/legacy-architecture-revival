"""Paired fixed-prefix estimands, conditional on three random policies."""
import json
from pathlib import Path
import sys
import numpy as np


def report(rows):
    assert len(rows)==384
    stats = {k:sum(r[k] for r in rows) for k in ('tied','changed','prefix_ns','policy_ns')}
    arms = ('B','T','R1','R2','R3')
    v = {a:np.array([r[a]['expected'] for r in rows]) for a in arms}
    v['R'] = np.mean([v[a] for a in arms[2:]],axis=0)
    for a in arms:
        stats[a] = dict(expected=v[a].sum(),actual=sum(r[a]['actual'] for r in rows),
                        final_ns=sum(r[a]['ns'] for r in rows),
                        gains=sum(r[a]['actual']>r['B']['actual'] for r in rows),
                        losses=sum(r[a]['actual']<r['B']['actual'] for r in rows))
    stats['R_expected'] = v['R'].sum()
    ix = np.random.default_rng(403).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for a in 'BR':
        diff = v['T']-v[a]
        sample = diff.reshape(24,16).mean(1)[ix].mean((1,2))
        lo,hi = np.quantile(sample,[.0125,.9875])
        stats['T-'+a] = dict(delta=diff.mean(),lo=lo,hi=hi,
            status='UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')
    return stats


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'audit.jsonl').open() as src:
        stats = report(list(map(json.loads,src)))
    with (root/'summary.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
