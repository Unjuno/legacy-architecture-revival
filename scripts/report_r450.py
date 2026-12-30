"""Paired hybrid contrasts, ns. Conditional on observed processing times."""
import json
from pathlib import Path
from statistics import NormalDist
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==90
z = NormalDist().inv_cdf(1-.05/24)
groups = []
for i,seed in enumerate((45001,45005,45009)):
    rec = {(r,a):v for s,r,a,*v in rows if s==seed}
    assert len(rec)==30
    g = dict(seed=seed,fit=41911+i,specialist=45021+i)
    times = {}
    for a in 'PTS':
        build,serve = [],[]
        assets = 'ps' if a=='S' else a.lower()
        size = sum((root/f'{seed}{k.upper()}.bin').stat().st_size for k in assets)
        for r in range(5):
            assert size==sum(rec[r,k][4] for k in assets)
            build.append(sum(sum(rec[r,k][:4]) for k in assets))
            serve.append(sum(rec[r,a][:2]))
        times[a] = np.add(build,serve)
        g[a] = dict(build=build,serve=serve,bytes=size)
    with np.load(root/f'{seed}.npz') as f:
        x = f['grid']
        mask = x[:,0]<=3
        g['routed'] = int(mask.sum())
        expected,actual = {},{}
        for a in 'PTS':
            expected[a] = f['opt']+f[a+'gap']
            n,r,y = f[a+'trace'].T
            actual[a] = n+x[:,2]*r/10
    for name,work in [('expected',expected),('actual',actual)]:
        total = {a:times[a]+40000*w.sum() for a,w in work.items()}
        g[name] = {a:t.tolist() for a,t in total.items()}
        for a in 'PT':
            diff = work[a]-work['S']
            saved = total[a]-total['S']
            point = np.median(times[a]-times['S'])+40000*diff.sum()
            assert abs(np.median(saved)-point)<.01
            radius = z*40000*diff.std(ddof=1)*np.sqrt(len(diff))
            g[name]['vs'+a] = dict(point=point,ci=[point-radius,point+radius],
                wins=int((saved>0).sum()),saved=saved.tolist(),
                fraction=(saved/total[a]).tolist())
    groups.append(g)
sizes = sum(g['S']['bytes']<=g['T']['bytes'] for g in groups)
report = dict(groups=groups,z=z,size=['FAIL','UNCERTAIN','UNCERTAIN','PASS'][sizes])
for name in ('expected','actual'):
    intervals = [g[name]['vs'+a]['ci'] for g in groups for a in 'PT']
    report[name] = ('PASS' if all(l>0 for l,u in intervals) else
                    'FAIL' if any(u<=0 for l,u in intervals) else 'UNCERTAIN')
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
