"""Same R212 tasks and scores, adding marginal prior controls."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as clock

import numpy as np
from acquisition import acquire
from r212 import assist, policy


def compare(models,priors):
    baseline = policy(models)

    def choose(rec,pool,trace):
        baseline(rec,pool,trace)
        for name,z in priors.items():
            start = clock()
            body = pool[pool[:,0]==pool[0,0],1:]
            winner = body[assist(body,z)].tobytes()
            elapsed = clock()-start
            rec[name] = dict(model=list(winner),ns=elapsed)
    return choose


if __name__=='__main__':
    root = Path(sys.argv[1])
    start = clock()
    with np.load('results/r181/train.npz') as data:
        y = data['y']
    counts = y.sum(0,dtype=np.int64)
    assert y.shape==(16384,55)
    binary = np.log((counts+1)/(len(y)-counts+1))
    categorical = binary.copy()
    categorical[:50] = np.log(counts[:50]+1)
    fit_ns = clock()-start
    start = clock()
    models = {}
    for seed in range(18101,18104):
        with np.load(f'results/r181/{seed}.npz') as data:
            models[seed] = tuple(data[f'arr_{i}'] for i in range(4))
    load_ns = clock()-start
    acquire(root,sys.argv[2],21301,40,[i for i in range(189,213) if i!=199],None,
            initial_policy=compare(models,dict(empirical=binary,categorical=categorical)))
    with (root/'fit.json').open('x') as out:
        json.dump(dict(counts=counts.tolist(),fit_ns=fit_ns,load_ns=load_ns),out,indent=2)
