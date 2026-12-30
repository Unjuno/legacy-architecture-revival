"""Paired hybrid contrasts, ns. Conditional on observed processing times."""
import json
from pathlib import Path
from statistics import NormalDist
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==78
fits = json.loads(Path('results/r419/meta.json').read_text())['fits']
z = NormalDist().inv_cdf(1-.05/24)
groups = []
for i,seed in enumerate((44801,44805,44809)):
    fit = next(f for f in fits if f['n']==80 and f['seed']==41911+i)
    training = sum(fit[k] for k in ('teacher_ns','fit_ns','pack_ns'))
    rec = {(r,a):v for s,r,a,*v in rows if s==seed}
    assert len(rec)==26
    g = dict(seed=seed,fit=fit['seed'])
    times = {}
    for a in 'PTH':
        build,serve = [],[]
        for r in range(5):
            grid = rec[r,'p'][0]
            tree = training+rec[r,'t'][0]
            build.append(dict(P=grid,T=tree,H=grid+tree)[a])
            serve.append(sum(rec[r,a][:2]))
        times[a] = np.add(build,serve)
        g[a] = dict(build=build,serve=serve)
    with np.load(root/f'{seed}.npz') as f:
        x = f['grid']
        mask = x[:,0]<=3
        g['routed'] = int(mask.sum())
        expected,actual = {},{}
        for a in 'PT':
            expected[a] = f['opt']+f[a+'gap']
            n,r,y = f[a+'trace'].T
            actual[a] = n+x[:,2]*r/10
    for name,work in [('expected',expected),('actual',actual)]:
        work['H'] = np.where(mask,work['T'],work['P'])
        total = {a:times[a]+40000*w.sum() for a,w in work.items()}
        g[name] = {a:t.tolist() for a,t in total.items()}
        for a in 'PT':
            diff = work[a]-work['H']
            saved = total[a]-total['H']
            point = np.median(times[a]-times['H'])+40000*diff.sum()
            assert abs(np.median(saved)-point)<.01
            radius = z*40000*diff.std(ddof=1)*np.sqrt(len(diff))
            g[name]['vs'+a] = dict(point=point,ci=[point-radius,point+radius],
                wins=int((saved>0).sum()),saved=saved.tolist(),
                fraction=(saved/total[a]).tolist())
    groups.append(g)
report = dict(groups=groups,z=z)
for name in ('expected','actual'):
    intervals = [g[name]['vs'+a]['ci'] for g in groups for a in 'PT']
    report[name] = ('PASS' if all(l>0 for l,u in intervals) else
                    'FAIL' if any(u<=0 for l,u in intervals) else 'UNCERTAIN')
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
