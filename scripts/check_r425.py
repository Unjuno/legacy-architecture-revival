"""Check all stop boundaries from prefix sums and account for historical costs."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from check_r421 import verdict

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r419 import split


def read(path):
    return json.loads(Path(path).read_text())


def report(root,compact=False):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    meta = read(root/'meta.json')['fits']
    assert len(runs)==(90 if compact else 60) and len(meta)==3
    seen = set(list(split())[:2048])
    grid = [(s,l,p) for s in range(1,36) for l in range(1,36)
            if s!=l for p in range(1,31)]
    rows = []
    for i,m in enumerate(meta):
        seed,fit = m['seed'],m['fit']
        assert (seed,fit)==(42501+i,41911+i)
        with gzip.open(f'results/r420/{fit}.bin.gz') as f:
            policies = np.frombuffer(f.read(),'u1').reshape(35700,2,158)
        with np.load(root/f'{seed}.npz') as f:
            ids,x = f['ids'],f['x']
            assert x.shape==(20000,80) and x.max()<=1
            unique,counts = np.unique(ids,return_counts=True)
            assert len(unique)==10000 and (counts==2).all() and unique.min()>=0
            specs = {grid[j] for j in unique}
            assert seen.isdisjoint(specs)
            seen.update(specs)
            prefix = np.pad(x.cumsum(axis=1,dtype=int),((0,0),(1,0)))
            rate = np.array([grid[j][0] for j in ids])
            route = dict(L=rate>0,T=rate<0,H=rate<=3,M=(17<=rate)&(rate<=19))
            if compact:
                route.update(C=route["H"],O=route["H"])
                with np.load(f"results/r425/{seed}.npz") as old:
                    assert all(np.array_equal(old[k],f[k]) for k in old.files)
            for a in 'LT':
                t = f[a]
                for j,s in enumerate(ids):
                    n = rounds = 0
                    while prefix[j,n]<2 and n-prefix[j,n]<79:
                        idx = 0 if n==0 else min(157,2*n-1+prefix[j,n])
                        n += int(policies[s,int(a=='T'),idx])
                        rounds += 1
                    assert tuple(t[j])==(n,rounds,prefix[j,80]>=2)
            for a in ("HMCO" if compact else "HM"):
                assert np.array_equal(f[a],np.where(route[a][:,None],f['L'],f['T']))
        with np.load(f'results/r420/{fit}-values.npz') as f:
            d,t = f['costs'][ids].T
        h = next(z for z in read('results/r419/meta.json')['fits'] if z['seed']==fit and z['n']==80)
        creation = m['convert_write_ns']+sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns'))
        arms = {}
        for a,mask in route.items():
            times = sorted((r,u+v) for s,r,b,u,v in runs if s==seed and b==a and min(u,v)>0)
            assert [r for r,_ in times]==list(range(5))
            session = sorted(v for _,v in times)[2]
            cpu = session+(0 if a=='L' else creation)
            gap = np.where(mask,0,t-d)
            units = float(gap.sum())
            arms[a] = dict(exact_requests=int(mask.sum()),session_ns=session,cpu_ns=cpu,
                           extra_units=units,relative=float(np.mean(gap/d)),cost_ns=cpu+80000*units)
        hybrid,lazy,tree = (arms[a] for a in 'HLT')
        saving = 1-hybrid['cost_ns']/min(arms[a]['cost_ns'] for a in 'LTM')
        assert 0<hybrid['extra_units']<tree['extra_units']
        low = max(0,(hybrid['cpu_ns']-tree['cpu_ns'])/(tree['extra_units']-hybrid['extra_units']))
        high = (lazy['cpu_ns']-hybrid['cpu_ns'])/hybrid['extra_units']
        rows.append(dict(seed=seed,arms=arms,saving=saving,lower_ns=low,upper_ns=high,
                         feasible=low<high,passed=saving>=.05 and hybrid['relative']<=.01))
    return dict(status=verdict([r['passed'] for r in rows]),results=rows)


if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(stats,indent=2),file=f)
