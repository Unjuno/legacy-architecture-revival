"""Audit archived routing, terminal evidence and paired realized costs."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
groups = json.loads((root/'summary.json').read_text())['groups']
assert [g['seed'] for g in groups]==[45001,45005,45009]
with np.load(root/'grid.npz') as grid:
    assert len(np.unique(grid['x'],axis=0))==11505
    assert grid['y'].shape==(11505,158)
for g in groups:
    seed = g['seed']
    with np.load(f'results/r450/{seed}.npz') as f,np.load(root/f'{seed}.npz') as d:
        x = f['grid']
        tape = np.unpackbits(f['tape'],axis=1)
        assert len(f['Sx'])==256
        for a in 'SML':
            src = f if a=='S' else d
            n,r,y = src[a+'trace'].astype(int).T
            assert np.all((r>0)&(r<=n)&(n<=80))
            pos = np.sum(tape*(np.arange(80)<n[:,None]),axis=1)
            assert np.all(np.where(y,pos>=2,n-pos>=79))
            assert np.array_equal(y,tape.sum(axis=1)>=2)
            work = n.sum()+np.dot(x[:,2],r)/10
            cpu = np.add(g[a]['build'],g[a]['serve'])
            assert np.max(abs(cpu+40000*work-g['actual'][a]))<.01
            if a!='S':
                other = src[a+'gap']-f['Sgap']
                delta = np.median(cpu-np.add(g['S']['build'],g['S']['serve']))
                assert abs(delta+40000*other.sum()-g['expected']['vs'+a]['point'])<.01
print('Verified all terminal decisions, realized costs and expected contrasts.')
