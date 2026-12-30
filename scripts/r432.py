"""Audit new high-turnover streams and the finite-grid tail constraints."""
import json
from pathlib import Path
import sys
import numpy as np
from r431 import report, main, verdict
from r419 import split


def analyze(root):
    blocks,values,optimal,grid = report(root,guards=True)
    train = set(list(split())[:2048])
    pool = np.random.default_rng(42700).permutation(
        [i for i,t in enumerate(grid) if tuple(t) not in train])
    for block in blocks:
        seed = block['seed']
        rng = np.random.default_rng(seed)
        order = rng.permutation(pool)
        positions = np.array([rng.permutation(20000)%10000 for _ in range(8)])
        ids = order[positions+3000*np.arange(8)[:,None]]
        draws = rng.integers(100,size=(160000,80))
        with np.load(root/f'{seed}.npz') as src:
            assert np.array_equal(ids,src['ids']) and len(np.unique(ids))==31000
            rates = grid[ids.ravel()]
            x = np.unpackbits(src['x'],axis=1)
            assert np.array_equal(x[:,:64],draws[:,:64]<rates[:,0,None])
            assert np.array_equal(x[:,64:],draws[:,64:]<rates[:,1,None])
        arms = block['arms']
        cost = {a:v['avoidable_ns'] for a,v in arms.items()}
        block['comparison'] = {}
        for a in 'WS':
            ratio = cost[a]/cost['Q']
            saving = 1-cost[a]/min(cost['A'],cost['B'])
            block['comparison'][a] = dict(ratio=ratio,saving=saving,
                                           time_pass=ratio<=1.1 and saving>=.05)
    tails,status = {},{}
    for a,v in values.items():
        gap = v/optimal-1
        bad = np.flatnonzero(gap>.01)
        tails[a] = dict(maximum=float(gap.max()),worst=grid[gap.argmax()].tolist(),
                        failures=[dict(spec=grid[i].tolist(),relative=float(gap[i])) for i in bad])
        if a in 'WS':
            status[a] = verdict([not len(bad) and b['comparison'][a]['time_pass'] for b in blocks])
    assert len(tails['Q']['failures'])==9
    return dict(status=status,tails=tails,blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        main(root,Path(sys.argv[2]),'ABQGWS',3000,43201)
    result = analyze(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
