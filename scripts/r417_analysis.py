"""Paired task uncertainty conditional on three trained schedules."""
import json
from pathlib import Path
import sys
import numpy as np


def report(rows):
    assert len(rows)==384
    x = {a:np.array([r[a] for r in rows]) for a in 'DMBRH'}
    stats = {}
    for a,v in x.items():
        stats[a] = dict(excess=v[:,:,0].mean(0).tolist(),same=v[:,:,1].sum(0).tolist(),
                        optimal=v[:,:,2].sum(0).tolist(),ns=v[:,:,3].sum(0).tolist())
    ix = np.random.default_rng(416).integers(128,size=(10000,3,128))+np.arange(3)[None,:,None]*128
    def draw(a,k):
        return x[a][:,:,k].mean(1)[ix].mean((1,2))
    loss = np.quantile(draw('R',0),[.0125,.9875])
    speed = np.quantile(draw('D',3)/draw('R',3),[.0125,.9875])
    stats['R_minus_B'] = float((x['R'][:,:,0]-x['B'][:,:,0]).mean())
    return dict(arms=stats,loss=loss.tolist(),speed=speed.tolist(),
                ratio=x['D'][:,:,3].sum()/x['R'][:,:,3].sum(),
                status='PASS' if loss[1]<=.01 and speed[0]>=2 else
                       'FAIL' if loss[0]>.01 or speed[1]<2 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'audit.jsonl').open() as src:
        result = report(list(map(json.loads,src)))
    with (root/'summary.json').open('x') as dst:
        print(json.dumps(result,indent=2),file=dst)
