"""Matched cache ablation using R467 inputs and archived descriptors."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock

import numpy as np
import sklearn
from r467 import blocks, coefficients, fast, fit, execute, N

ARMS = ('CF','DF','CB','DB','CK','DK')


def run(root):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    src = Path('results/r467')
    prior = {(v['seed'],v['block']):v['trials'][0] for v in
             map(json.loads,(src/'runs.jsonl').read_text().splitlines()) if v['reuse']}
    with (root/'runs.jsonl').open('x') as log:
        for seed in range(46601,46625):
            rng = np.random.default_rng(seed+50000)
            train = np.random.default_rng(seed+1000).uniform(1,[35,35,30],(N,3))
            with np.load(src/f'{seed}-1.npz') as data:
                ref = data['widths']
            planners,builds,cache = [],[],{}
            for rep in range(3):
                start = clock()
                mat = coefficients()
                cs = clock()-start
                start = clock()
                tree = fit(train,seed)
                ds = clock()-start
                planners.append(dict(C=lambda x,m=mat: fast(x,m),D=tree.predict))
                builds.append(dict(C=cs,D=ds))
            for b,(x,tape,keys) in enumerate(blocks(seed,True)):
                truth = tape.sum(axis=1)>=2
                record = dict(seed=seed,block=b,trials=[])
                if not b:
                    record['build'] = builds
                for rep in range(3):
                    trial = {}
                    for arm in rng.permutation(ARMS):
                        a,mode = arm
                        plan = planners[rep][a]
                        start = clock()
                        swap = x[:,0]<x[:,1]
                        if mode=='B':
                            d = np.concatenate([plan(x[:N//2]),plan(x[N//2:])])
                        elif mode=='K' and b:
                            d = np.concatenate([cache[rep,a][keys],plan(x[N//2:])])
                        else:
                            d = plan(x)
                            if mode=='K':
                                cache[rep,a] = d[:N//2].copy()
                        split = clock()
                        n,r,y = execute(tape,swap,d)
                        assert np.array_equal(y,truth)
                        elapsed = clock()-split
                        assert np.array_equal(d,ref[b,int(a=='D')])
                        work = float((n+r*x[:,2]/10).sum())
                        assert work==prior[seed,b][a][2]
                        trial[arm] = [split-start,elapsed,work]
                    record['trials'].append(trial)
                print(json.dumps(record),file=log,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]))
