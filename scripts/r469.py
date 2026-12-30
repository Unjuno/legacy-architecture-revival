"""Independent fresh planning chunk comparison."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock

import numpy as np
import sklearn
from r467 import blocks, coefficients, fast, fit, execute, N

ARMS = ('CF','DF','CB','DB','CQ','DQ')

def run(root):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root.mkdir()
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,sklearn=sklearn.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                MHz=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as log:
        for seed in range(46901,46925):
            rng = np.random.default_rng(seed+50000)
            train = np.random.default_rng(seed+1000).uniform(1,[35,35,30],(N,3))
            saved = []
            planners,builds = [],[]
            for rep in range(3):
                start = clock()
                mat = coefficients()
                cs = clock()-start
                start = clock()
                tree = fit(train,seed)
                ds = clock()-start
                planners.append(dict(C=lambda x,m=mat: fast(x,m),D=tree.predict))
                builds.append(dict(C=cs,D=ds))
            for b,(x,tape,keys) in enumerate(blocks(seed,False)):
                widths = {}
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
                        elif mode=='Q':
                            d = np.concatenate([plan(x[j:j+1024]) for j in range(0,N,1024)])
                        else:
                            d = plan(x)
                        split = clock()
                        n,r,y = execute(tape,swap,d)
                        assert np.array_equal(y,truth)
                        elapsed = clock()-split
                        assert np.array_equal(d,widths.setdefault(a,d))
                        work = float((n+r*x[:,2]/10).sum())
                        trial[arm] = [split-start,elapsed,work]
                    record['trials'].append(trial)
                saved.append([widths['C'],widths['D']])
                print(json.dumps(record),file=log,flush=True)
            np.savez_compressed(root/f'{seed}.npz',widths=np.asarray(saved,'u1'))


if __name__=='__main__':
    run(Path(sys.argv[1]))
