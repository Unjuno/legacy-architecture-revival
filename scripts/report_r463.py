"""Matched net savings with invariant work differences. Durations in ns."""
from pathlib import Path
import json
import sys
import numpy as np
from mix462 import mixtures

root = Path(sys.argv[1])
src = Path('results/r462')
prior = {(s,r,a):v for s,r,k,a,*v in map(json.loads,(src/'runs.jsonl').read_text().splitlines())
         if k==9412}
control = {g['seed']:g['9412'] for g in json.loads((src/'summary.json').read_text())['units']}
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
runs = {(s,r,h,a):v for s,r,h,a,*v in rows}
assert len(rows)==len(runs)==432 and len(prior)==144
units = []
for s in range(46201,46225):
    _,x,_ = next(item for item in mixtures(s) if item[0]==9412)
    mask = x[:,0]<=3
    assert mask.sum()==9412
    with np.load(src/f'{s}.npz') as f:
        diff = f['A9412trace'][mask].astype(int)-f['U9412trace'][mask]
        assert not diff[:,2].any()
        work = dict(expected=(f['A9412expected'][mask]-f['U9412expected']).sum(),
                    actual=diff[:,0].sum()+np.dot(diff[:,1],x[mask,2])/10)
    for k,value in work.items():
        assert abs(value-control[s][k]['work'])<1e-7
    g = dict(seed=s,work=work)
    for h in (1,2,4):
        item = {}
        for a in 'AU':
            build,serve = [],[]
            for r in range(3):
                v = prior[s,r,a]
                w = runs[s,r,h,a]
                assert w[-3]==runs[s,0,h,a][-3]
                assert w[-2]==runs[s,0,2,a][-2]
                assert w[-1]==runs[s,0,h,'A'][-1]
                if h==2:
                    assert w[-3]==v[-1]
                build.append(sum(v[:3])+v[5]+(v[4] if a=='U' else 0))
                assert build[-1]+sum(v[7:9])==control[s][a]['cpu'][r]
                serve.append(sum(w[:2]))
            item[a] = dict(build=build,serve=serve)
        cpu = {a:np.add(item[a]['build'],item[a]['serve']) for a in 'AU'}
        item['processing'] = np.median(cpu['A']-cpu['U'])
        for k,value in work.items():
            item[k] = item['processing']+40000*value
        g[str(h*80000)] = item
    units.append(g)

out = dict(units=units)
ix = np.random.default_rng(46399).integers(24,size=(20000,24))
for name in ('expected','actual'):
    values = {k:np.array([g[k][name] for g in units]) for k in ('80000','160000','320000')}
    values['change'] = values['320000']-values['80000']
    out[name] = {}
    for key,v in values.items():
        lo,hi = np.quantile(v[ix].mean(axis=1),[.003125,.996875])
        assert lo<hi
        if key=='change':
            status = ('PASS' if lo>=-2e6 and hi<=2e6 else
                      'FAIL' if hi < -2e6 or lo > 2e6 else 'UNCERTAIN')
        else:
            status = 'PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN'
        out[name][key] = dict(mean=v.mean(),positive=int((v>0).sum()),ci=[lo,hi],status=status)
assert np.allclose(out['expected']['change']['ci'],out['actual']['change']['ci'],atol=.001,rtol=0)
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
