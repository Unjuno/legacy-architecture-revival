"""Compare continuous schedule keys, CPU costs and original-rate regret."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
import scipy
from scipy.stats import binomtest
from r433 import score
from check_r421 import verdict

ARMS = 'AQKW'
SIZES = (20000,5000)
SEEDS = range(43401,43404)


def draws(seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    return [rng.uniform(lo,hi,size=(n,3)) for n,lo,hi in
            zip(SIZES,([1,1,1],[3,1,20]),([35,35,30],[5,5,30]))]


def project(x,a):
    y = x.copy()
    if a!='A':
        mask = x[:,0]>(4 if a=='W' else 3)
        late = np.where(x[:,1]<=17,9,26)
        if a=='K':
            late[x[:,1]<=4] = 2
        y[mask,1] = (late+(x[:,0]==late))[mask]
    return y


def collect(root,worker,seeds=SEEDS,arms=ARMS,projection=project,cached=False):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(affinity=cpu,python=sys.version,numpy=np.__version__,scipy=scipy.__version__,
                cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
                revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as log:
        for seed in seeds:
            grids = draws(seed)
            proc = subprocess.run([worker,str(seed)],input=np.vstack(grids).tobytes(),
                                  capture_output=True,check=True)
            src = io.BytesIO(proc.stdout)
            timings = iter(proc.stderr.decode().splitlines())
            for grid in grids:
                n = len(grid)
                opt = np.frombuffer(src.read(8*n),'<f8')
                data = dict(grid=grid,opt=opt)
                for a in arms:
                    key = np.frombuffer(src.read(24*n),'<f8').reshape(n,3)
                    assert np.array_equal(key,projection(grid,a))
                    if not cached:
                        assert len(np.unique(key,axis=0))==n
                    data[a] = np.frombuffer(src.read(158*n),'u1').reshape(n,158)
                for rep in range(5):
                    for _ in arms:
                        size,r,a,ns,*extra = next(timings).split()
                        assert (int(size),int(r))==(n,rep)
                        assert src.read(158*n)==data[a].tobytes()
                        assert len(extra)==int(cached)
                        print(json.dumps([seed,n,rep,a,int(ns),*map(int,extra)]),file=log)
                np.savez_compressed(root/f'{seed}-{n}.npz',**data)
            assert not src.read() and not list(timings)


def report(root):
    runs = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(runs)==len(SEEDS)*len(SIZES)*len(ARMS)*5
    rows,summary = [],{}
    for j,n in enumerate(SIZES):
        gaps = []
        for seed in SEEDS:
            with np.load(root/f'{seed}-{n}.npz') as f:
                x = f['grid']
                assert np.array_equal(x,draws(seed)[j])
                assert np.max(np.abs(score(x,f['A'])-f['opt']))<1e-9
                gap = np.array([score(x,f[a])/f['opt']-1 for a in 'QKW'])
                assert gap.min()>-1e-9
                gaps.append(gap)
                times = {}
                for a in ARMS:
                    samples = sorted((r,t) for s,k,r,b,t in runs if (s,k,b)==(seed,n,a) and t>0)
                    assert [r for r,t in samples]==list(range(5))
                    times[a] = sorted(t for _,t in samples)[2]
                rows.append(dict(seed=seed,n=n,ns=times,saving=1-times['K']/times['A'],
                                 violations=(gap>.01).sum(axis=1).tolist(),
                                 worst_K=x[gap[1].argmax()].tolist(),maximum_K=float(gap[1].max())))
        g = np.hstack(gaps)
        bad = g>.01
        stats = {}
        for a,v in zip('QKW',g):
            count = int((v>.01).sum())
            test = binomtest(count,len(v))
            stats[a] = dict(above=count,maximum=float(v.max()),mean=float(v.mean()),
                            ci95=list(test.proportion_ci()),
                            upper95=binomtest(count,len(v),alternative='less').proportion_ci().high)
        summary[n] = dict(stats=stats,fixed=int((bad[0]&~bad[1]).sum()),
                          broken=int((~bad[0]&bad[1]).sum()),same=int((bad[0]==bad[1]).sum()))
    peak = max(r['maximum_K'] for r in rows)
    return dict(quality='UNCERTAIN' if abs(peak-.01)<=1e-9 else 'PASS' if peak<.01 else 'FAIL',
                speed=verdict([r['saving']>=.2 for r in rows if r['n']==20000]),
                strata=summary,blocks=rows)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)>2:
        collect(root,sys.argv[2])
    result = report(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
