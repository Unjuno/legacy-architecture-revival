"""Paired conditional deployment analysis. All times are ns."""
from pathlib import Path
import json
import sys
import numpy as np
from r440 import inputs

root = Path(sys.argv[1])
from streams460 import retained_inputs
long_run = sys.argv[2:]==['--retain-four']
fused = long_run or sys.argv[2:]==['--fused']
first = 46001 if long_run else 45901 if fused else 45801
if fused:
    checks = list(map(json.loads,(root/'parity.jsonl').read_text().splitlines()))
    assert checks==[[s,True] for s in [*range(45651,45683),*range(45801,45825)]]
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==144
records = {(s,r,a):v for s,r,a,*v in rows}
assert len(records)==144
units = []
for s in range(first,first+24):
    x,tape = retained_inputs(s) if long_run else inputs(s+50)
    low = x[:,0]<=3
    g = dict(seed=s,regional=int(low.sum()))
    with np.load(root/f'{s}.npz') as f:
        for arm in 'AU':
            n,r,y = f[arm+'trace'].T
            assert np.array_equal(y,tape.sum(axis=1)>=2)
            assert np.all((r>0)&(r<=n)&(n<=80))
            pos = (tape*(np.arange(80)<n[:,None])).sum(axis=1)
            assert np.all(np.where(y,pos>=2,n-pos>=79))
            cpu = []
            for rep in range(3):
                v = records[s,rep,arm]
                assert v[-1]==f[arm+'digest'].item()
                assert v[:5]==records[s,rep,'A'][:5] and v[6]==records[s,rep,'A'][6]
                cpu.append(sum(v[:3])+v[5]+v[7]+v[8]+(v[4] if arm=='U' else 0))
            g[arm] = dict(cpu=cpu,expected=f[arm+'expected'].sum(),actual=(n+x[:,2]*r/10).sum())
        for k in ('trace','expected'):
            assert np.array_equal(f['A'+k][~low],f['U'+k][~low])
    times = np.array([records[s,r,'A'][3:5] for r in range(3)])
    g['speed'] = np.median(times[:,0]-2*times[:,1])
    g['ref'],g['fast'] = np.median(times,axis=0)
    for k in ('expected','actual'):
        g[k] = g['A'][k]-g['U'][k]
        saving = np.subtract(g['A']['cpu'],g['U']['cpu'])+40000*g[k]
        g[k+'_ns'] = np.median(saving)
        g[k+'_fraction'] = np.median(saving/(np.array(g['A']['cpu'])+40000*g['A'][k]))
    units.append(g)
ix = np.random.default_rng(first+98).integers(24,size=(20000,24))
out = dict(units=units)
for key in ('speed','expected','actual','expected_ns','actual_ns'):
    v = np.array([g[key] for g in units])
    lo,hi = np.quantile(v[ix].mean(axis=1),[.005,.995])
    assert lo<hi
    out[key] = dict(mean=v.mean(),ci=[lo,hi],wins=int((v>0).sum()),
                    verdict='PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
