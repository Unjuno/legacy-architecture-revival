"""Compare complete refresh against frozen shortlist on the same answers."""
import ctypes as ct
import hashlib
import sys
from pathlib import Path
from time import perf_counter_ns as clock

import numpy as np
from acquisition import acquire
from r190 import record


def refresh(lib, trace, extra, pool, cutoff, log):
    lib.refresh56.argtypes = [ct.c_void_p]*3
    start = clock()
    canonical = min(pool[pool[:, 0] == pool[:, 0].min(), 1:].tolist())
    tie_ns = clock()-start
    start = clock()
    observations = np.concatenate([trace, extra])
    out = np.empty_like(pool)
    stats = np.empty(6, np.int32)
    n = lib.refresh56(observations.ctypes.data, out.ctypes.data, stats.ctypes.data)
    if n != 1024:
        raise ValueError(n)
    winner = out[0, 1:].tolist()
    elapsed = clock()-start
    log.update(best=int(out[0,0]), canonical=canonical, cutoff=cutoff, tie_ns=tie_ns,
               fresh=winner, fresh_digest=hashlib.sha256(out.tobytes()).hexdigest(),
               refresh_ns=elapsed, stats=stats.tolist())


if __name__ == "__main__":
    acquire(Path(sys.argv[1]), sys.argv[2], 20701, 56, [i for i in range(189,207) if i!=199], record, refresh)
