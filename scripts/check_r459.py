"""Reconstruct each selection from the archived labels and verify paired costs."""
from pathlib import Path
import json
import sys
import numpy as np
from leaf457 import select
from r440 import inputs
from streams460 import retained_inputs

root = Path(sys.argv[1])
summary = json.loads((root/'summary.json').read_text())
for g in summary['units']:
    seed = g['seed']
    x,tape = retained_inputs(seed) if seed>=46001 else inputs(seed+50)
    with np.load(root/f'{seed}.npz') as f:
        lines = (root/f'{seed}A.txt').read_text().splitlines()
        reference,_ = select(lines,f['z'],f['y'])
        assert reference['U']==(root/f'{seed}U.txt').read_text().splitlines()
        for k in ('expected','actual'):
            totals = {}
            for a in 'AU':
                n,r,y = f[a+'trace'].T
                work = f[a+'expected'].sum() if k=='expected' else n.sum()+np.dot(x[:,2],r)/10
                totals[a] = np.array(g[a]['cpu'])+40000*work
            assert abs(np.median(totals['A']-totals['U'])-g[k+'_ns'])<.01
print('Verified 24 reference trees and both cost contrasts.')
