"""Independent regional CART refit and audit of nested work changes."""
import json
from pathlib import Path
import sys
import subprocess
import numpy as np
from mix462 import mixtures, COUNTS
from r419 import DecisionTreeRegressor, pack
from leaf457 import route
from r440 import score

root,teacher = map(Path,sys.argv[1:])
summary = json.loads((root/'summary.json').read_text())
assert [g['seed'] for g in summary['units']]==list(range(46201,46225))
for g in summary['units']:
    s = g['seed']
    with np.load(root/f'{s}.npz') as f:
        z,y = f['z'],f['y']
        rng = np.random.default_rng(s)
        cells = np.indices((8,4,8)).reshape(3,-1).T
        design = (cells+rng.random((256,3)))/[8,4,8]
        assert np.array_equal(z,1+design[rng.permutation(256)]*[2,34,29])
        assert y.tobytes()==subprocess.check_output([teacher],input=z.tobytes())
        model = DecisionTreeRegressor(random_state=45550,min_samples_leaf=2).fit(z,y)
        assert pack(model.tree_)+'\n'==(root/f'{s}A.txt').read_text()
        streams = list(mixtures(s))
        ix = np.flatnonzero(streams[-1][1][:,0]<=3)
        low = streams[-1][1][ix]
        scores = {}
        for a in 'AU':
            lines = (root/f'{s}{a}.txt').read_text().splitlines()
            table = np.zeros((int(lines[0]),158),'u1')
            for i,line in enumerate(lines[1:]):
                fields = line.split()
                if int(fields[0])<0:
                    table[i] = np.array(fields[4:],int)
            scores[a] = score(low,table[route(lines,low)])
        for k,x,_ in streams:
            m = x[ix,0]<=3
            assert m.sum()==k
            for a in 'AU':
                assert np.array_equal(f[f'{a}{k}trace'][ix[m]],f[f'{a}{COUNTS[-1]}trace'][ix[m]])
            delta = (scores['A'][m]-scores['U'][m]).sum()
            assert abs(delta-g[str(k)]['expected']['work'])<1e-7
print('Verified 24 refits, all labels and all regional expected work contrasts.')
