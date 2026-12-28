"""Score approximate policies under the original, unrounded probabilities."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from check_r427 import read, verdict
from r427 import main


def expected(grid,policy):
    # Independent closed form for zero or one positives in the chosen batch.
    s,l,price = grid.T/100
    v = np.zeros((81,3,len(s)))
    ix = np.arange(len(s))
    for n in reversed(range(80)):
        for e in range(int(n==79),min(1,n)+1):
            k = policy[:,max(0,min(157,2*n-1+e))].astype(int)
            assert np.all((k>0)&(n+k<=80))
            early = np.minimum(k,max(64-n,0))
            late = k-early
            zero = (1-s)**early*(1-l)**late
            one = zero*(early*s/(1-s)+late*l/(1-l))
            v[n,e] = k+10*price+zero*v[n+k,e,ix]+one*v[n+k,e+1,ix]
    return v[0,0].copy()


def check_trace(policy,ids,tape,trace):
    ix = np.arange(ids.size)
    prefix = np.pad(tape.cumsum(axis=1,dtype=int),((0,0),(1,0)))
    n = np.zeros(ids.size,int)
    rounds = n.copy()
    for _ in range(80):
        e = prefix[ix,n]
        live = ix[(e<2)&(n-e<79)]
        if not len(live):
            break
        slot = np.clip(2*n[live]-1+e[live],0,157)
        n[live] += policy[ids.ravel()[live],slot]
        rounds[live] += 1
    assert np.array_equal(trace.reshape(-1,3),np.c_[n,rounds,prefix[:,-1]>=2])


def report(root,guards=False):
    variants = "QGWS" if guards else "QG"
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    fits = read(root/'meta.json')['fits']
    assert len(runs)==120*(2+len(variants)) and len(fits)==3
    grid = np.array([(s,l,p) for s in range(1,36) for l in range(1,36)
                     if s!=l for p in range(1,31)])
    index = {tuple(t):j for j,t in enumerate(grid)}
    keys = dict(A=np.arange(len(grid)),B=np.minimum(np.arange(len(grid)),3060))
    for a in variants:
        s,l,p = grid.T
        center = np.where(l<=17,9,26) if a!='G' else np.repeat(np.arange(3,34,5),5)[l-1]
        keep = s<=3
        if a=='W':
            keep |= s==4
        if a=='S':
            keep |= (s==4)&(l<=3)
        target = np.where(keep,l,center+(center==s))
        keys[a] = np.array([index[t] for t in zip(s,target,p)])
        assert len(np.unique(keys[a]))==dict(Q=4980,G=9780,W=5940,S=5070)[a]
    blocks = []
    for i,m in enumerate(fits):
        seed,fit = m['seed'],m['fit']
        assert (seed,fit)==((43201 if guards else 42901)+i,41911+i)
        with gzip.open(f'results/r420/{fit}.bin.gz') as f:
            exact,tree = np.frombuffer(f.read(),'u1').reshape(-1,2,158).transpose(1,0,2)
        with np.load(f'results/r420/{fit}-values.npz') as f:
            d,t = f['costs'].T
        with np.load(root/f'{seed}.npz') as f:
            if not guards:
                with np.load(f'results/r429/3000/{seed}.npz') as old:
                    assert all(np.array_equal(f[k],old[k]) for k in ('ids','x','X','H'))
            ids,tape = f['ids'],np.unpackbits(f['x'],axis=1)
            if guards:
                check_trace(exact,ids,tape,f['X'])
                hybrid = tree.copy()
                hybrid[:3060] = exact[:3060]
                check_trace(hybrid,ids,tape,f['H'])
            for a in variants:
                check_trace(exact[keys[a]],ids,tape,f[a])
        if i==0:
            assert np.max(np.abs(expected(grid,exact)-d))<1e-9
            approx = {a:expected(grid,exact[keys[a]]) for a in variants}
        assert np.max(np.abs(expected(grid,tree)-t))<1e-9
        h = next(z for z in read('results/r419/meta.json')['fits'] if z['seed']==fit and z['n']==80)
        training = m['convert_write_ns']+sum(h[k] for k in ('teacher_ns','fit_ns','pack_ns'))
        arms = {}
        for a,values in dict(A=d,B=np.where(grid[:,0]<=3,d,t),**approx).items():
            assert np.min(values-d)>-1e-9
            occupied = set()
            misses = []
            for stream in ids:
                batch = set(keys[a][stream])
                if a=='B':
                    batch.discard(3060)
                misses.append(len(batch-occupied))
                occupied.update(batch)
            times = []
            for rep in range(5):
                samples = sorted(r[3:] for r in runs if r[:3]==[seed,rep,a])
                assert [r[0] for r in samples]==list(range(8))
                assert [r[-1] for r in samples]==misses
                assert all(b==w==0 and min(u,v)>0 for _,b,u,v,w,_ in samples)
                times.append(sum(u+v for _,_,u,v,_,_ in samples))
            cpu = sorted(times)[2]+(training if a=='B' else 0)
            gap = (values-d)[ids]
            arms[a] = dict(misses=misses,cpu_ns=cpu,relative=float(np.mean(gap/d[ids])),
                           avoidable_ns=float(cpu+80000*gap.sum()),
                           total_ns=float(cpu+80000*values[ids].sum()))
        if guards:
            blocks.append(dict(seed=seed,arms=arms))
            continue
        best = min(arms[a]['avoidable_ns'] for a in 'AB')
        saving = 1-arms['Q']['avoidable_ns']/best
        blocks.append(dict(seed=seed,arms=arms,saving=saving,
                           passed=saving>=.05 and arms['Q']['relative']<=.01))
    if guards:
        return blocks,approx,d,grid
    return dict(status=verdict([r['passed'] for r in blocks]),blocks=blocks)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        main(root,Path(sys.argv[2]),'ABQG',3000)
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
