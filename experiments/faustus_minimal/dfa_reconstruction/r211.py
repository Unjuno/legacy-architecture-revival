"""Fit conditional rank counts from archived R210 labels and collect probes."""
import ctypes as ct
import json
from pathlib import Path
import sys
from time import perf_counter_ns as clock

import numpy as np
from acquisition import acquire
from r190 import record


def fit():
    start = clock()
    previous = json.loads(Path('results/r210/fit.json').read_text())
    counts = np.ones((2,16),np.int32)
    seen = set()
    tied = []
    for folder in ('r207','r208/frozen','r209'):
        for line in (Path('results')/folder/'runs.jsonl').open():
            r = json.loads(line)
            key = str(r['key'])
            assert key not in seen
            seen.add(key)
            loss = r['48']['loss']
            gate = loss.count(min(loss))>1
            if gate:
                tied.append(key)
            rank = previous['ranks'][key]
            if rank is not None:
                counts[int(gate),rank] += 1
    assert seen==previous['ranks'].keys()
    assert (counts.sum(0)-1).tolist()==previous['weights']
    return dict(weights=previous['weights'],conditional=counts.tolist(),tied=tied,
                prior_ns=previous['total_ns'],fit_ns=clock()-start)


def policy(fitted):
    weights = np.array(fitted['weights']+sum(fitted['conditional'],[]),np.int32)
    def branch(lib, rec, pool, extend, answer):
        lib.extend211.argtypes = extend.argtypes+[ct.c_void_p,ct.c_int]
        for mode,name in enumerate(('learned','conditional','fallback','rule')):
            start = clock()
            extra = np.empty((8,2),np.int32)
            stats = np.empty(3,np.int32)
            loss = np.empty(1024,np.uint8)
            k = lib.extend211(pool.ctypes.data,answer,extra.ctypes.data,stats.ctypes.data,
                              loss.ctypes.data,weights.ctypes.data,mode)
            if not 0<=k<1024:
                raise ValueError(k)
            model = pool[k,1:].tobytes()
            elapsed = clock()-start
            rec[name] = dict(trace=extra.tolist(),model=list(model),selected=k,extend_ns=elapsed)
    return branch


if __name__ == '__main__':
    root = Path(sys.argv[1])
    fitted = fit()
    acquire(root,sys.argv[2],21101,56,[i for i in range(189,211) if i!=199],record,
            probe_policy=policy(fitted))
    with (root/'fit.json').open('x') as out:
        json.dump(fitted,out,indent=2)
