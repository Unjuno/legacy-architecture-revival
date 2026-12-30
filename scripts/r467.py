"""Matched R466 execution with optional explicit recurring slots."""
from r466 import N, WIDTH, choose, execute, fit
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import sklearn


def coefficients():
    j = np.arange(80)[:,None]
    rounds = (j%WIDTH==0).astype(float)
    return rounds*np.minimum(WIDTH,80-j),rounds


def fast(x,mat):
    early,late = x[:,:2].T/100
    swap = early<late
    first = np.where(swap,late,early)
    last = np.where(swap,early,late)
    j = np.arange(79)
    p = np.where(j<np.where(swap,16,64)[:,None],first[:,None],last[:,None])
    zero = np.ones((len(x),80))
    odds = np.zeros_like(zero)
    np.cumprod(1-p,axis=1,out=zero[:,1:])
    np.cumsum(p/(1-p),axis=1,out=odds[:,1:])
    odds[:,:79] += 1
    live = zero*odds
    scores = live@mat[0]+(x[:,2:3]/10)*(live@mat[1])
    return scores.argmin(axis=1)+1


def blocks(seed,reuse):
    rng = np.random.default_rng(seed+(30000 if reuse else 20000))
    for i in range(16):
        x = rng.uniform(1,[35,35,30],(N,3))
        keys = None
        if reuse:
            if i==0:
                slots = x[:N//2].copy()
            else:
                keys = rng.permutation(N//2)
                x[:N//2] = slots[keys]
        tape = rng.random((N,80))<np.where(np.arange(80)<64,x[:,0,None],x[:,1,None])/100
        yield x,tape,keys


def run(root):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    log = (root/'runs.jsonl').open('x')
    for seed in range(46601,46625):
        rng = np.random.default_rng(seed+40000)
        train = np.random.default_rng(seed+1000).uniform(1,[35,35,30],(N,3))
        old = np.random.default_rng(seed).uniform(1,[35,35,30],(N,3))
        with np.load(f'results/r466/{seed}-uniform.npz') as data:
            ref = data['D']
        for reuse in (False,True):
            builds = []
            for rep in range(3):
                start = clock()
                mat = coefficients()
                cs = clock()-start
                start = clock()
                tree = fit(train,seed)
                ds = clock()-start
                assert np.array_equal(tree.predict(old),ref)
                builds.append(dict(C=cs,D=ds,S=0))
            cache = {}
            saved = []
            for b,(x,tape,keys) in enumerate(blocks(seed,reuse)):
                truth = tape.sum(axis=1)>=2
                record = dict(seed=seed,reuse=reuse,block=b,trials=[])
                if not b:
                    record['build'] = builds
                widths = {}
                for rep in range(3):
                    trial = {}
                    for a in rng.permutation(list('SCD')):
                        start = clock()
                        swap = x[:,0]<x[:,1]
                        fresh = x if keys is None else x[N//2:]
                        if a=='D':
                            d = tree.predict(fresh)
                        elif a=='C':
                            d = fast(fresh,mat)
                        else:
                            d = choose(fresh,True)
                        if keys is not None:
                            d = np.concatenate([cache[rep,a][keys],d])
                        elif reuse:
                            cache[rep,a] = d[:N//2].copy()
                        split = clock()
                        n,r,y = execute(tape,swap,d)
                        assert np.array_equal(y,truth)
                        elapsed = clock()-split
                        assert np.array_equal(widths.setdefault(a,d),d)
                        trial[a] = [split-start,elapsed,float((n+r*x[:,2]/10).sum())]
                    record['trials'].append(trial)
                assert np.array_equal(widths['C'],widths['S'])
                saved.append([widths['S'],widths['D']])
                print(json.dumps(record),file=log,flush=True)
            np.savez_compressed(root/f'{seed}-{int(reuse)}.npz',widths=np.array(saved,'u1'))
    log.close()


if __name__=='__main__':
    run(Path(sys.argv[1]))
