"""Check trajectory occupancy, execution boundaries and cumulative charges."""
from check_r425 import read,split,verdict
from pathlib import Path
import sys
import json
import gzip
import numpy as np


def report(root,extended=False,step=None,resident=False):
    arms = 'LPTAB' if resident else 'LPT' if step is not None else 'CEPTLF' if extended else 'CEPT'
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    meta = read(root/'meta.json')['fits']
    assert len(runs)==120*len(arms) and len(meta)==3
    train = set(list(split())[:2048])
    grid = [(s,l,p) for s in range(1,36) for l in range(1,36)
            if s!=l for p in range(1,31)]
    rows = []
    for i,m in enumerate(meta):
        seed,fit = m['seed'],m['fit']
        assert (seed,fit)==((42701 if step is None else 42901)+i,41911+i)
        with gzip.open(f'results/r420/{fit}.bin.gz') as f:
            policies = np.frombuffer(f.read(),'u1').reshape(35700,2,158)
        with np.load(root/f'{seed}.npz') as f:
            ids = f['ids']
            x = np.unpackbits(f['x'],axis=1)
            assert ids.shape==(8,20000) and x.shape==(160000,80)
            if extended and step is None:
                with np.load(f'results/r427/{seed}.npz') as old:
                    assert all(np.array_equal(old[k],f[k]) for k in old.files)
            visited,unseen = set(),[]
            seen = set()
            cold,fresh = [],[]
            for stream in ids:
                unique,counts = np.unique(stream,return_counts=True)
                assert len(unique)==10000 and (counts==2).all() and unique.min()>=0
                assert train.isdisjoint(grid[j] for j in unique)
                routed = {j for j in unique if grid[j][0]<=3}
                cold.append(len(routed))
                fresh.append(len(routed-seen))
                seen.update(routed)
                unseen.append(len(set(unique)-visited))
                visited.update(unique)
            if step is not None:
                assert unseen==[10000]+[step]*7
                for left,right in zip(ids,ids[1:]):
                    assert len(set(left)&set(right))==10000-step
            prefix = np.pad(x.cumsum(axis=1,dtype=int),((0,0),(1,0)))
            ix = np.arange(len(x))
            for a in ('HTX' if extended else 'HT'):
                n = np.zeros(len(x),int)
                rounds = n.copy()
                col = np.where((a=='X')|((ids.ravel()<3060)&(a=='H')),0,1)
                for _ in range(80):
                    e = prefix[ix,n]
                    j = ix[(e<2)&(n-e<79)]
                    if not len(j):
                        break
                    slot = np.clip(2*n[j]-1+e[j],0,157)
                    n[j] += policies[ids.ravel()[j],col[j],slot]
                    rounds[j] += 1
                assert np.array_equal(f[a].reshape(-1,3),np.c_[n,rounds,prefix[:,-1]>=2])
        with np.load(f'results/r420/{fit}-values.npz') as f:
            d,t = f['costs'][ids].transpose(2,0,1)
        h = next(z for z in read('results/r419/meta.json')['fits'] if z['seed']==fit and z['n']==80)
        creation = m['convert_write_ns']+sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns'))
        full,priced = {},{}
        for a in arms:
            trajectories = []
            for rep in range(5):
                samples = sorted(r[3:] for r in runs if r[:3]==[seed,rep,a])
                assert [r[0] for r in samples]==list(range(8))
                for s,build,setup,online,write,miss in samples:
                    assert miss==({'A':unseen,'B':fresh,'L':unseen,'P':fresh,'C':cold}.get(a,[0]*8)[s])
                    assert (write>0)==(a in 'PL' and (miss>0 or s==0))
                    assert (build>0)==(a in 'EF' and s==0) and min(setup,online)>0
                trajectories.append(np.cumsum([sum(r[1:5]) for r in samples])+(0 if a in 'LFA' else creation))
            med = np.median(trajectories,axis=0)
            full[a] = med.astype(int).tolist()
            extra = np.where((a in 'LFA')|((ids<3060)&(a!='T')),0,t-d).sum(axis=1)
            priced[a] = (med+80000*extra.cumsum()).astype(float).tolist()
        if step is not None:
            best = min(priced[a][-1] for a in 'PT')
            exact = full['L'][-1]
            baseline = float(d.sum())*80000
            gap = np.where(ids<3060,0,t-d)
            rows.append(dict(seed=seed,misses=unseen,routed=fresh,cpu_ns=full,priced_ns=priced,
                             total_ns={a:v[-1]+baseline for a,v in priced.items()},
                             lazy_saving=1-exact/best,hybrid_saving=1-priced['P'][-1]/exact,
                             relative=float(np.mean(gap/d))))
            continue
        if extended:
            best = min(full[a][-1] for a in 'LFA')
            metrics = {}
            for a in 'PTE':
                gap = np.where((ids<3060)&(a!='T'),0,t-d)
                excess = float(np.mean(gap/d))
                saving = 1-priced[a][-1]/best
                metrics[a] = dict(relative=excess,saving=saving,
                                  parity_ns=float((best-full[a][-1])/gap.sum()),
                                  passed=saving>=.05 and excess<=.01)
            rows.append(dict(seed=seed,misses=unseen,cpu_ns=full,priced_ns=priced,metrics=metrics))
            continue
        saving,lead = {},{}
        for a in 'CP':
            saving[a] = 1-full['E'][-1]/full[a][-1]
            lead[a] = next((k+1 for k in range(8) if all(x<y for x,y in
                            zip(full['E'][k:],full[a][k:]))),None)
        rows.append(dict(seed=seed,cold=cold,fresh=fresh,cpu_ns=full,priced_ns=priced,
                         saving=saving,sustained=lead))
    if step is not None:
        return rows
    if extended:
        return dict(status={a:verdict([r['metrics'][a]['passed'] for r in rows]) for a in 'PT'},rows=rows)
    return dict(status={a:verdict([r['saving'][a]>=.05 for r in rows]) for a in 'CP'},rows=rows)


if __name__=='__main__':
    root = Path(sys.argv[1])
    data = report(root,extended=sys.argv[2:]==['--full'])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(data,indent=2),file=f)
