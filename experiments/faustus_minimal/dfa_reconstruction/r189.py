from pathlib import Path
import sys,time
import numpy as np
import random
from acquisition import acquire

clock = time.perf_counter_ns

def compile_tie(pool,key):
    loss = pool[:,0].astype(int)
    idx = loss.argsort(kind='stable')[:16]
    idx = idx[loss[idx]<=loss[idx[0]]+12]
    weights = 19**(loss[idx[-1]]-loss[idx])
    tables = pool[idx,1:]
    bits = np.array(random.Random(key+400000000).choices([0,1],k=256*71)).reshape(256,71)
    states = np.zeros((len(idx),256),int)
    for bit in bits.T:
        states = tables[np.arange(len(idx))[:,None],2*states+bit]
    votes = (tables[:,10,None]>>states)&1
    margin = weights@(2*votes.astype(np.int64)-1)
    labels = np.where(margin==0,votes[0],margin>0)
    mismatch = (votes!=labels).sum(1)
    return int(idx[mismatch.argmin()]),mismatch.tolist()


def record(log,n,pool,key,updated,k):
    start = clock()
    ties = int((updated==updated[k]).sum())
    log.update(ties=ties,gate_ns=clock()-start)
    if n<64 and ties>1:
        start = clock()
        winner,errors = compile_tie(pool,key)
        log.update(compiled=winner,mismatch=errors,compile_ns=clock()-start)


if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],18901,64,[],record)
