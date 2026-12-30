"""Account for both assets in H. Durations in ns."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==54
fits = json.loads(Path('results/r419/meta.json').read_text())['fits']
groups = []
for j,seed in enumerate((44601,44605,44609)):
    fit = next(f for f in fits if f['n']==80 and f['seed']==41911+j)
    training = sum(fit[k] for k in ('teacher_ns','fit_ns','pack_ns'))
    records = {(r,a):v for s,r,a,*v in rows if s==seed}
    assert len(records)==18
    with np.load(root/f'{seed}.npz') as d,np.load(f'results/r446/{seed}.npz') as f:
        ix = d['ix']
        x = f['grid']
        assert np.array_equal(ix,np.flatnonzero(x[:,0]<=3))
        g = dict(seed=seed,count=len(ix))
        base = f['Pgap']
        assert abs(base[ix]).max()<1e-9
        for a in 'PTHC':
            gap = f['Tgap'] if a=='T' else base.copy()
            tr = f[('T' if a=='T' else 'P')+'trace']
            if a in 'HC':
                gap[ix] = d[a+'gap']
                tr[ix] = d[a+'trace']
            assert np.array_equal(tr[:,2],f['Ptrace'][:,2])
            work = float((f['opt']+gap).sum())
            actual = float((tr[:,0]+tr[:,1]*x[:,2]/10).sum())
            delta = (gap-base)[ix]
            radius = 1.96*delta.std(ddof=1)/np.sqrt(len(ix))
            build,service = [],[]
            for r in range(3):
                b = records[r,'p'][0] if a!='T' else 0
                if a in 'HT':
                    b += training+records[r,'t'][0]
                build.append(b)
                service.append(sum(records[r,a][:2]))
            cpu = np.array(build)+service
            g[a] = dict(service=service,build=build,penalty=delta.mean(),
                        ci=[delta.mean()-radius,delta.mean()+radius],
                        work=work,actual=actual,full=(cpu+80000*work).tolist(),
                        realized=(cpu+80000*actual).tolist())
        def med(a,k):
            return np.median(g[a][k])
        deficit = med('P','service')-med('T','service')
        assert deficit>0
        for a in 'HC':
            g[a]['removed'] = (med('P','service')-med(a,'service'))/deficit
            for k in ('full','realized'):
                g[a][k+'_delta'] = med(a,k)-med('P',k)
        groups.append(g)
gate = ['FAIL','UNCERTAIN','UNCERTAIN','PASS']
report = dict(groups=groups)
for a in 'HC':
    report[a] = dict(speed=gate[sum(g[a]['removed']>=.5 for g in groups)],
                     cost=gate[sum(g[a]['full_delta']<0 for g in groups)])
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
