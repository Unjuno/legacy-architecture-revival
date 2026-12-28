"""Supervise action costs under optimal continuation, with fixed masked decoding."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import warnings
import numpy as np
import sklearn
from sklearn.neural_network import MLPRegressor
from r416 import STATES,INDEX,SCALE,specs,solve,compile_slots,build


def targets(spec):
    short,long,price = spec
    value = {}
    labels = np.zeros((18,10))
    for n,e in reversed(STATES):
        zero,one = 1,0
        costs = []
        for k in range(1,11-n):
            rate = short if n+k<=8 else long
            zero,one = zero*(100-rate),one*(100-rate)+zero*rate
            costs.append((10*k+price)*SCALE[10-n]+zero*value.get((n+k,e),0)
                         +one*value.get((n+k,e+1),0))
        best = value[n,e] = min(costs)
        labels[INDEX[n,e],:len(costs)] = -np.log1p([(v-best)/(10*SCALE[10-n]) for v in costs])
    return labels.ravel()


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),affinity=cpu,
                revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,sklearn=sklearn.__version__,fits=[])
    start = clock()
    tasks = list(specs())
    x = np.array(tasks[:2048])/[35.,35.,30.]
    meta['spec_ns'] = clock()-start
    start = clock()
    y = np.array([solve(t)[0] for t in tasks[:2048]])
    hard = np.eye(10)[y-1].reshape(len(x),-1)
    meta['hard_ns'] = clock()-start
    start = clock()
    soft = np.stack([targets(t) for t in tasks[:2048]])
    meta['cost_ns'] = clock()-start
    np.savez_compressed(root/'training.npz',spec=tasks[:2048],slots=y,cost=soft)
    nets = {}
    for seed in range(41611,41614):
        with np.load(f'results/r416/{seed}.npz') as f:
            nets[seed,'M'] = tuple(f.values())
        for a,labels in [('B',hard),('R',soft)]:
            with warnings.catch_warnings(record=True) as log:
                warnings.simplefilter('always')
                start = clock()
                model = MLPRegressor(hidden_layer_sizes=(64,),max_iter=80,batch_size=64,random_state=seed,
                                     n_iter_no_change=81,tol=0).fit(x,labels)
                elapsed = clock()-start
            assert model.n_iter_==80
            net = (*model.coefs_,*model.intercepts_)
            nets[seed,a] = net
            np.savez(root/f'{seed}{a}.npz',*net)
            meta['fits'].append(dict(seed=seed,arm=a,fit_ns=elapsed,bytes=sum(t.nbytes for t in net),
                                     loss=model.loss_curve_,warnings=[str(w.message) for w in log]))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for i,t in enumerate(tasks[2048:]):
            rng = random.Random(417000+i)
            runs = []
            for seed in range(41611,41614):
                for rep in range(3):
                    for arm in rng.sample('DMBRH',5):
                        net = nets[seed,arm if arm in 'MB' else 'R']
                        start = clock()
                        slots = build(t,arm,net,x,y)
                        table = compile_slots(slots)
                        ns = clock()-start
                        runs.append([seed,rep,arm,slots,ns])
            print(json.dumps(dict(spec=t,seed=41601+i//128,runs=runs)),file=dst)


if __name__=='__main__':
    main(Path(sys.argv[1]))
