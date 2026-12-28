"""Audit archived inputs, traces and costs without native binaries."""
import json
from pathlib import Path
import sys
import numpy as np
from r440 import inputs

root = Path(sys.argv[1])
report = json.loads((root/'summary.json').read_text())
hybrid = sys.argv[2:]==['--hybrid']
seeds = [44801,44805,44809] if hybrid else [44601,44605,44609]
specialist = sys.argv[2:]==['--specialist']
if specialist:
    seeds = [45001,45005,45009]
assert [g['seed'] for g in report['groups']]==seeds
price = 40000 if hybrid or specialist else 80000
for g in report['groups']:
    with np.load(root/f"{g['seed']}.npz") as f:
        grid = f['grid']
        tape = np.unpackbits(f['tape'],axis=1)
        for j in range(4):
            x,y = inputs(g['seed']+j)
            sl = slice(80000*j,80000*(j+1))
            assert np.array_equal(grid[sl],x) and np.array_equal(tape[sl],y)
        for a in ('PTS' if specialist else 'PTH' if hybrid else 'PT'):
            def routed(key):
                if a!='H':
                    return f[a+key]
                v = f['P'+key]
                mask = grid[:,0]<=3
                v[mask] = f['T'+key][mask]
                return v
            n,r,answer = routed('trace').astype(int).T
            assert np.array_equal(answer,tape.sum(axis=1)>=2)
            assert np.all((r>0)&(r<=n)&(n<=80))
            # Stopping certificates must already hold on the observed prefix.
            pos = (tape*(np.arange(80)<n[:,None])).sum(axis=1)
            assert np.all(np.where(answer,pos>=2,n-pos>=79))
            realized = n.sum()+np.dot(r,grid[:,2])/10
            expected = f['opt'].sum()+routed('gap').sum()
            for name,work in [('actual',realized),('expected',expected)]:
                full = np.array(g[a]['build'])+g[a]['serve']+work*price
                assert np.max(abs(full-g[name][a]))<.01
print('Verified 12 streams, stopping certificates and costs.')
