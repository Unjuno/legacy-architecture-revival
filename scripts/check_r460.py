"""Regenerate strata, DP labels and retained output dimensions."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

root,teacher = map(Path,sys.argv[1:])
groups = json.loads((root/'summary.json').read_text())['units']
assert [g['seed'] for g in groups]==list(range(46001,46025))
streams = set()
xs,ys = [],[]
for g in groups:
    seed = g['seed']
    start = 46051+4*(seed-46001)
    streams.update(range(start,start+4))
    rng = np.random.default_rng(seed)
    unit = ((np.indices((8,4,8)).reshape(3,-1).T+rng.random((256,3)))/[8,4,8])
    with np.load(root/f'{seed}.npz') as f:
        assert np.array_equal(f['z'],1+unit[rng.permutation(256)]*[2,34,29])
        xs.append(f['z'])
        ys.append(f['y'])
        for a in 'AU':
            assert f[a+'trace'].shape==(320000,3)
            assert f[a+'expected'].shape==(320000,)
assert streams==set(range(46051,46147))
assert len(np.unique(np.vstack(xs),axis=0))==6144
assert subprocess.check_output([teacher],input=np.vstack(xs).tobytes())==np.vstack(ys).tobytes()
print('Verified all 6144 labels, 96 distinct input seeds and retained output dimensions.')
