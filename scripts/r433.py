"""Exhaustive interpolation audit with exact and representative policy costs."""
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter
import numpy as np
from r431 import expected


def score(grid,policy):
    return np.concatenate([expected(grid[i:i+4096],policy[i:i+4096])
                           for i in range(0,len(grid),4096)])


def collect(root,worker):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = perf_counter()
    raw = subprocess.check_output([worker])
    elapsed = perf_counter()-start
    meta = dict(affinity=cpu,worker_seconds=elapsed,python=sys.version,numpy=np.__version__,
                cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
                revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'))
    data = np.frombuffer(raw,dtype=[('value','<f8'),('policy','u1',158)])
    half = np.array([(s,l,p) for s in range(2,71) for l in range(2,71) if s!=l
                     for p in range(2,61)],dtype=np.int16)
    grid = half/2
    legacy = (half%2==0).all(axis=1)
    assert len(data)==len(grid)==276828 and legacy.sum()==35700
    with gzip.open('results/r420/41911.bin.gz') as f:
        old = np.frombuffer(f.read(),'u1').reshape(-1,2,158)[:,0]
    assert np.array_equal(data['policy'][legacy],old)
    optimum = data['value']
    exact = score(grid,data['policy'])
    err = float(np.max(abs(exact-optimum)))
    assert err<1e-9
    s,l,p = half.T
    rep = np.where(l<=34,18,52)
    rep += 2*(rep==s)
    index = np.full((71,71,61),-1,int)
    index[s,l,p] = np.arange(len(grid))
    keys = index[s,rep,p]
    assert keys.min()>=0
    cost = score(grid,data['policy'][keys])
    assert np.min(cost-optimum)>-1e-9
    block = np.zeros(len(grid),int)
    remaining = np.flatnonzero(~legacy)
    for i,seed in enumerate(range(43301,43304)):
        order = np.random.default_rng(seed).permutation(remaining)
        n = len(remaining)//(3-i)
        block[order[:n]] = seed
        remaining = order[n:]
    assert not len(remaining)
    np.savez_compressed(root/'audit.npz',half=half,block=block,policy=data['policy'],
                        optimum=optimum,exact=exact,keys=keys,approx=cost)
    meta.update(max_oracle_delta=err,collection_seconds=perf_counter()-start)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


def report(root):
    with np.load(root/'audit.npz') as f:
        grid = f['half']/2
        block = f['block']
        exact,approx,opt = f['exact'],f['approx'],f['optimum']
        keys = f['keys']
    early,late,_ = grid.T
    q = early<=3
    guards = dict(Q=q,S=q|((early==4)&(late<=3)),W=early<=4,I=q|((early<=4)&(late<=3)))
    old = json.loads(Path('results/r432/summary.json').read_text())['tails']
    results = {}
    for a,mask in guards.items():
        gap = np.where(mask,exact,approx)/opt-1
        stats = {}
        for b in [0,43301,43302,43303,'new']:
            ix = np.flatnonzero(block!=0 if b=='new' else block==b)
            v = gap[ix]
            worst = ix[v.argmax()]
            stats[str(b)] = dict(n=len(ix),above=int((v>.01).sum()),mean=float(v.mean()),
                                 maximum=float(v.max()),worst=grid[worst].tolist())
        if a!='I':
            failures = grid[(block==0)&(gap>.01)].tolist()
            assert failures==[t['spec'] for t in old[a]['failures']]
            assert abs(stats['0']['maximum']-old[a]['maximum'])<1e-9
        status = 'descriptive'
        if a in 'SW':
            peak = stats['new']['maximum']
            status = 'UNCERTAIN' if abs(peak-.01)<=1e-9 else 'FAIL' if peak>.01 else 'PASS'
        bad = np.flatnonzero((block!=0)&(gap>.01))
        results[a] = dict(status=status,stats=stats,
                          distinct=len(np.unique(np.where(mask,np.arange(len(grid)),keys))),
                          failures_by_early={str(x):int((early[bad]==x).sum()) for x in np.unique(early[bad])})
    return results


if __name__=='__main__':
    root = Path(sys.argv[1])
    collect(root,sys.argv[2])
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
