"""Branch from shared evidence, holding decoder order fixed."""
from pathlib import Path
import sys
from time import perf_counter_ns as clock

import numpy as np

from acquisition import acquire
from r190 import record
from r193 import refresh


def branches(lib, trace, rec, pool, extend, answer):
    for mode in ('order','fresh'):
        log = {}
        start = clock()
        if mode == 'order':
            index = np.lexsort(pool.T[::-1])
            source = pool[index]
        else:
            source = refresh(lib,trace,np.array(rec[48]['trace'],np.int32),pool,None,log)
        prep = clock()-start
        start = clock()
        extra = np.empty((8,2),np.int32)
        stats = np.empty(3,np.int32)
        updated = np.empty(1024,np.uint8)
        k = extend(source.ctypes.data,answer,extra.ctypes.data,stats.ctypes.data,updated.ctypes.data)
        if not 0<=k<1024:
            raise ValueError(k)
        if mode == 'order':
            losses = np.empty_like(updated)
            losses[index] = updated
        else:
            # Score the new queries against the original decoder list.
            losses = pool[:,0].copy()
            ids = np.arange(len(pool))
            for word,y in extra:
                state = np.zeros(len(pool),np.int32)
                for bit in bin(int(word)+1)[3:]:
                    state = pool[ids,1+2*state+int(bit)]
                losses += ((pool[:,11]>>state)&1)!=y
        winner = int(losses.argmin())
        model = pool[winner,1:].tobytes()
        elapsed = clock()-start
        log.update(trace=extra.tolist(),selected=winner,model=list(model),
                   prep_ns=prep,extend_ns=elapsed,source_winner=k)
        rec[mode] = log


if __name__ == '__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],20901,56,
            [i for i in range(189,209) if i!=199],record)
