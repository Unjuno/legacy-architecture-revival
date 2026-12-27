"""Generate adaptive questions from fitted rank frequencies."""
import ctypes as ct
import json
from pathlib import Path
import shutil
import sys
from time import perf_counter_ns as clock

import numpy as np

from acquisition import acquire
from r190 import record


def policy(weights):
    def branch(lib, rec, pool, extend, answer):
        lib.extend194.argtypes = extend.argtypes
        lib.extend210.argtypes = extend.argtypes+[ct.c_void_p]
        for name, fn in [('order',extend),('learned',lib.extend210),('analytic',lib.extend194)]:
            start = clock()
            source = pool
            if name=='order':
                index = np.lexsort(pool.T[::-1])
                source = pool[index]
            extra = np.empty((8,2),np.int32)
            stats = np.empty(3,np.int32)
            loss = np.empty(1024,np.uint8)
            k = fn(source.ctypes.data,answer,extra.ctypes.data,stats.ctypes.data,
                   loss.ctypes.data,*([weights.ctypes.data] if name=='learned' else []))
            if not 0<=k<1024:
                raise ValueError(k)
            if name=='order':
                original = np.empty_like(loss)
                original[index] = loss
                k = int(original.argmin())
            model = pool[k,1:].tobytes()
            elapsed = clock()-start
            rec[name] = dict(trace=extra.tolist(),model=list(model),selected=k,extend_ns=elapsed)
    return branch


if __name__ == '__main__':
    root = Path(sys.argv[1])
    fit = Path(sys.argv[3])
    raw = json.loads(fit.read_text())['weights']
    assert len(raw)==16 and all(type(x) is int and 1<=x<=1153 for x in raw)
    acquire(root,sys.argv[2],21001,56,[i for i in range(189,210) if i!=199],record,
            probe_policy=policy(np.array(raw,np.int32)))
    shutil.copyfile(fit,root/'fit.json')
