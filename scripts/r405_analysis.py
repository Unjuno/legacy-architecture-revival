"""Matched actual recoveries and measured construction components."""
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    with (root/'audit.jsonl').open() as src:
        rows = list(map(json.loads,src))
    with (root/'tasks.jsonl').open() as src:
        raw = list(map(json.loads,src))
    assert len(rows)==len(raw)==384 and [r['key'] for r in rows]==[r['key'] for r in raw]
    v = {a:np.array([r[a] for r in rows]) for a in ['B','T','R','late']}
    flagged = [r for r in rows if r['count']>1]
    stats = dict(flagged=len(flagged),changed=sum(r['changed'] for r in rows),
                 flagged_errors=sum(1-r['B'] for r in flagged),
                 flagged_errors_inside=sum(r['inside'] and not r['B'] for r in flagged),
                 screen_ns=sum(r['screen_ns'] for r in raw),
                 unique_screen_ns=sum(r['screen_ns'] for r in raw if len(r['tables'])==22))
    for a,x in v.items():
        stats[a] = dict(exact=int(x.sum()),gains=int(sum(x>v['B'])),losses=int(sum(x<v['B'])))
        if a!='late':
            stats[a].update({k:sum(r[a][k] for r in raw) for k in ('choice_ns','solve_ns')})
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
    with (root/'summary.json').open('x') as out:
        print(json.dumps(report(root),indent=2),file=out)
