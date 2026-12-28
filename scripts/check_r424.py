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


def report(root):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    meta = read(root/'meta.json')['fits']
    assert len(runs)==60 and len(meta)==3
    seen = set(list(split())[:2048])
    grid = [(s,l,p) for s in range(1,36) for l in range(1,36)
            if s!=l for p in range(1,31)]
    rows = []
    for i,m in enumerate(meta):
        seed,fit = m['seed'],m['fit']
        assert (seed,fit)==(42401+i,41911+i)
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
            realized = {}
            for col,key in enumerate(('exact','tree')):
                t = f[key]
                for j,s in enumerate(ids):
                    n = rounds = 0
                    while prefix[j,n]<2 and n-prefix[j,n]<79:
                        idx = 0 if n==0 else min(157,2*n-1+prefix[j,n])
                        n += int(policies[s,col,idx])
                        rounds += 1
                    assert tuple(t[j])==(n,rounds,prefix[j,80]>=2)
                realized[key] = float(np.sum(t[:,0]+t[:,1]*(ids%30+1)*.1))
        with np.load(f'results/r420/{fit}-values.npz') as f:
            d,t = f['costs'][ids].T
        h = next(z for z in read('results/r419/meta.json')['fits'] if z['seed']==fit and z['n']==80)
        old = read('results/r422/meta.json')['fits'][i]
        pack = next(z for z in read('results/r423/meta.json')['fits'] if z['seed']==42101+i and z['arm']=='P')
        creation = dict(D=0,L=0,T=m['convert_write_ns']+sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns')),
                        P=old['compute']+sum(z['build']+z['write'] for z in old['dictionaries'].values())
                        +pack['build']+pack['write'])
        session = {}
        for a in creation:
            times = sorted((r,u+v) for s,r,b,u,v in runs if s==seed and b==a and min(u,v)>0)
            assert [r for r,_ in times]==list(range(5))
            session[a] = sorted(v for _,v in times)[2]
        full = {k:v+session[k] for k,v in creation.items()}
        best = min(full[k] for k in 'DLP')
        saving = 1-full['T']/best
        excess = float(np.mean(t/d-1))
        delta = float((t-d).sum())
        rows.append(dict(seed=seed,session=session,creation=creation,full=full,saving=saving,
                         realized=realized,excess=excess,extra_units=delta,
                         parity_ns=(best-full['T'])/delta if delta>0 else None,
                         passed=saving>=.2 and excess<=.01))
    return dict(status=verdict([r['passed'] for r in rows]),results=rows)


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report(root),indent=2),file=f)
