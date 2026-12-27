"""One balanced query with a fixed structural ranking."""
from pathlib import Path
import random
import sys
from time import perf_counter_ns as clock

import numpy as np
from acquisition import acquire
from r215 import predict


def choose(rec,pool,answer):
    start = clock()
    body = pool[pool[:,0]==pool[0,0],1:]
    slots = np.column_stack((body[:,:10],(body[:,10,None]>>np.arange(5))&1))
    scores = sum(np.bincount(col)[col] for col in slots.T)
    order = np.argsort(-scores,kind='stable')
    tables = body[order].tolist()
    rec.update(base=tables[0],ties=len(body),base_ns=clock()-start)
    if len(body)==1:
        return
    for mode in ('target','random'):
        start = clock()
        if mode=='target':
            states = np.zeros((len(body),511),np.uint8)
            ix = np.arange(len(body))[:,None]
            for depth in range(8):
                lo,hi = (1<<depth)-1,(2<<depth)-1
                edges = states[:,lo:hi]*2
                states[:,hi:2*hi+1:2] = body[ix,edges]
                states[:,hi+1:2*hi+1:2] = body[ix,edges+1]
            ones = ((body[:,10,None]>>states)&1).sum(0)
            q = int(np.minimum(ones,len(body)-ones).argmax())
        else:
            q = random.Random(rec['key']+9000000).randrange(511)
        y = int(answer(q))
        winner = next((t for t in tables if predict(t,q)==y),tables[0])
        rec[mode] = dict(q=q,y=y,model=winner,ns=clock()-start)


if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],21701,41,
            [i for i in range(189,217) if i!=199],None,pair_policy=choose)
