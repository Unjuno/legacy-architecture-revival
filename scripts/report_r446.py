"""Paired full deployment cost and conditional uncertainty for retained streams."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
fits = json.loads(Path('results/r419/meta.json').read_text())['fits']
assert len(rows)==63
groups = []
for i in range(3):
    seed = 44601+4*i
    fit = next(f for f in fits if f['seed']==41911+i and f['n']==80)
    training = sum(fit[k] for k in ('teacher_ns','fit_ns','pack_ns'))
    times = {}
    s = dict(seed=seed,fit=fit['seed'])
    for a in 'PT':
        def series(arm):
            r = sorted(row for row in rows if row[0]==seed and row[2]==arm)
            assert [v[1] for v in r]==list(range(5))
            return np.array([v[3:] for v in r])
        live = series(a)
        build = series(a.lower())[:,0]+(training if a=='T' else 0)
        serve = live[:,0]+live[:,1]
        times[a] = build+serve
        s[a] = dict(build=build.tolist(),serve=serve.tolist(),cpu=times[a].tolist())
    with np.load(root/f'{seed}.npz') as f:
        price = f['grid'][:,2]/10
        expected = {a:f['opt']+f[a+'gap'] for a in 'PT'}
        actual = {}
        for a in 'PT':
            n,r,y = f[a+'trace'].T
            actual[a] = n+price*r
        assert np.array_equal(f['Ptrace'][:,2],f['Ttrace'][:,2])
    for label, work in [('expected',expected),('actual',actual)]:
        d = work['T']-work['P']
        assert len(d)==320000 and d.sum()>0
        radius = 1.96*d.std(ddof=1)/np.sqrt(len(d))
        total = {a:times[a]+80000*work[a].sum() for a in 'PT'}
        saved = total['T']-total['P']
        parity = (times['P']-times['T'])/d.sum()
        assert np.allclose(saved,(80000-parity)*d.sum(),rtol=1e-9,atol=.01)
        s[label] = dict(mean=d.mean(),ci=[d.mean()-radius,d.mean()+radius],
                        wins=int((saved>0).sum()),parity=parity.tolist(),
                        saved=saved.tolist(),fraction=(saved/total['T']).tolist(),
                        P=total['P'].tolist(),T=total['T'].tolist())
    groups.append(s)
report = dict(groups=groups)
for label in ['expected','actual']:
    report[label] = ['FAIL','UNCERTAIN','UNCERTAIN','PASS'][sum(
        g[label]['wins']==5 for g in groups)]
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
