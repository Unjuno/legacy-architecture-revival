"""Charge R460 construction once and substitute measured prefix service."""
import json
from pathlib import Path
import sys
import numpy as np
from streams460 import retained_inputs

root = Path(sys.argv[1])
src = Path('results/r460')
prior = {(s,r,a):v for s,r,a,*v in map(json.loads,(src/'runs.jsonl').read_text().splitlines())}
runs = {(s,r,h,a):v for s,r,h,a,*v in map(json.loads,(root/'runs.jsonl').read_text().splitlines())}
assert len(prior)==144 and len(runs)==432
old = {u['seed']:u for u in json.loads((src/'summary.json').read_text())['units']}
units = []
for s in range(46001,46025):
    x,tape = retained_inputs(s)
    unit = dict(seed=s)
    with np.load(src/f'{s}.npz') as f:
        work = {}
        for a in 'AU':
            n,r,y = f[a+'trace'].T
            assert np.array_equal(y,tape.sum(axis=1)>=2)
            work[a] = dict(expected=f[a+'expected'],actual=n+x[:,2]*r/10)
            assert runs[s,0,4,a][-1]==f[a+'digest'].item()
        for h in (1,2,4):
            count = 80000*h
            result = {}
            cpu = {}
            for a in 'AU':
                setup,service = [],[]
                for rep in range(3):
                    v = prior[s,rep,a]
                    w = runs[s,rep,h,a]
                    assert w[-1]==runs[s,0,h,a][-1]
                    build = sum(v[:3])+v[5]+(v[4] if a=='U' else 0)
                    assert build+v[7]+v[8]==old[s][a]['cpu'][rep]
                    setup.append(build)
                    service.append(w[0]+w[1])
                cpu[a] = np.add(setup,service)
                result[a] = dict(build=setup,service=service)
            for k in ('expected','actual'):
                totals = {a:cpu[a]+40000*work[a][k][:count].sum() for a in 'AU'}
                delta = (work['A'][k][:count]-work['U'][k][:count]).sum()
                if h==4:
                    assert abs(delta-old[s][k])<1e-7
                saving = totals['A']-totals['U']
                assert np.max(abs(saving-(cpu['A']-cpu['U']+40000*delta)))<.01
                result[k] = dict(work=delta,savings=saving.tolist(),median=np.median(saving),
                                 fraction=np.median(saving/totals['A']))
            unit[str(count)] = result
    units.append(unit)

ix = np.random.default_rng(46199).integers(24,size=(20000,24))
report = dict(units=units)
for k in ('expected','actual'):
    d = {size:np.array([g[size][k]['median'] for g in units])
         for size in ('80000','160000','320000')}
    d['change'] = d['320000']-d['80000']
    report[k] = {}
    for key,v in d.items():
        lo,hi = np.quantile(v[ix].mean(axis=1),[.003125,.996875])
        assert lo<hi
        verdict = 'PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN'
        report[k][key] = dict(mean=v.mean(),ci=[lo,hi],wins=int((v>0).sum()),verdict=verdict)
with (root/'summary.json').open('x') as f:
    print(json.dumps(report,indent=2),file=f)
