"""Paired hybrid contrasts, ns. Conditional on observed processing times."""
import json
from pathlib import Path
from statistics import NormalDist
import sys
import numpy as np
from r440 import inputs

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==45
z = NormalDist().inv_cdf(1-.05/24)
groups = []
for i,seed in enumerate((45201,45217,45233)):
    rec = {(r,a):v for s,r,a,*v in rows if s==seed}
    assert len(rec)==15
    g = dict(seed=seed,asset=45001+4*i)
    times,expected,actual = {},{},{}
    with np.load(root/f'{seed}.npz') as f:
        for a in 'MLS':
            assert all(rec[r,a][-1]==f[a+'digest'].item() for r in range(5))
            times[a] = np.array([sum(rec[r,a][:2]) for r in range(5)])
            g[a] = dict(serve=times[a].tolist())
            expected[a] = f[a+'expected']
            actual[a] = np.empty(1280000)
        traces = {a:f[a+'trace'] for a in 'MLS'}
    for j in range(16):
        x,tape = inputs(seed+j)
        sl = slice(80000*j,80000*(j+1))
        truth = tape.sum(axis=1)>=2
        for a in 'MLS':
            n,r,y = traces[a][sl].T
            assert np.array_equal(y,truth)
            assert np.all((r>0)&(r<=n)&(n<=80))
            pos = np.sum(tape*(np.arange(80)<n[:,None]),axis=1)
            assert np.all(np.where(y,pos>=2,n-pos>=79))
            actual[a][sl] = n+x[:,2]*r/10
    for name,work in [('expected',expected),('actual',actual)]:
        total = {a:times[a]+40000*w.sum() for a,w in work.items()}
        g[name] = {a:t.tolist() for a,t in total.items()}
        for a in 'ML':
            diff = work[a]-work['S']
            saved = total[a]-total['S']
            point = np.median(times[a]-times['S'])+40000*diff.sum()
            assert abs(np.median(saved)-point)<.01
            radius = z*40000*diff.std(ddof=1)*np.sqrt(len(diff))
            g[name]['vs'+a] = dict(point=point,work_ns=40000*diff.sum(),ci=[point-radius,point+radius],
                wins=int((saved>0).sum()),saved=saved.tolist(),
                fraction=(saved/total[a]).tolist())
    groups.append(g)
report = dict(groups=groups,z=z)
for name in ('expected','actual'):
    for a in 'ML':
        intervals = [g[name]['vs'+a]['ci'] for g in groups]
        report[name+a] = ('PASS' if all(l>0 for l,u in intervals) else
                          'FAIL' if any(u<=0 for l,u in intervals) else 'UNCERTAIN')
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
