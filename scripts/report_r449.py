"""Reconstruct full paired costs, time in ns."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==72
groups = []
for seed in (44801,44805,44809):
    records = {(r,a):v for s,r,a,*v in rows if s==seed}
    assert len(records)==24
    g = dict(seed=seed)
    with np.load(root/f'{seed}.npz') as d,np.load(f'results/r448/{seed}.npz') as f:
        ix = d['ix']
        x = f['grid']
        assert np.array_equal(ix,np.flatnonzero(x[:,0]<=3))
        gaps = {}
        for a in 'THSG':
            b = 'T' if a=='T' else 'P'
            gap,tr = f[b+'gap'],f[b+'trace']
            if a=='H':
                gap[ix],tr[ix] = f['Tgap'][ix],f['Ttrace'][ix]
            elif a in 'SG':
                gap[ix],tr[ix] = d[a+'gap'],d[a+'trace']
            assert np.array_equal(tr[:,2],f['Ttrace'][:,2])
            gaps[a] = gap[ix]
            work = float((f['opt']+gap).sum())
            realized = float((tr[:,0]+tr[:,1]*x[:,2]/10).sum())
            build,serve,sizes = [],[],[]
            for r in range(3):
                assets = 'h' if a=='T' else 'p'+a.lower()
                build.append(sum(sum(records[r,k][:4]) for k in assets))
                sizes.append(sum(records[r,k][4] for k in assets))
                serve.append(sum(records[r,a][:2]))
            assert len(set(sizes))==1
            cpu = np.add(build,serve)
            g[a] = dict(build=build,serve=serve,bytes=sizes[0],
                        routed_gap=gaps[a].mean(),work=work,realized=realized,
                        full=(cpu+40000*work).tolist(),actual=(cpu+40000*realized).tolist())
        for a in 'HGT':
            diff = gaps['S']-gaps[a]
            radius = 1.96*diff.std(ddof=1)/np.sqrt(len(ix))
            c = dict(ci=[diff.mean()-radius,diff.mean()+radius])
            for k in ('build','full','actual'):
                c[k] = np.median(np.subtract(g[a][k],g['S'][k]))
            g['vs'+a] = c
        groups.append(g)
gate = ['FAIL','UNCERTAIN','UNCERTAIN','PASS']
report = dict(groups=groups,size=gate[sum(g['S']['bytes']<=g['T']['bytes'] for g in groups)])
for k in ('build','full'):
    report[k] = gate[sum(g['vsH'][k]>0 for g in groups)]
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
