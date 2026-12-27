"""Jointly optimize fixed response codes, with R218 controls."""
from itertools import combinations
from pathlib import Path
import sys
from time import perf_counter_ns as clock
import numpy as np
from acquisition import acquire
from r218 import branch
from r215 import predict


def joint(votes):
    # Complementing an entire column preserves distinct code counts.
    first = {}
    for q,col in enumerate(zip(*votes)):
        cut = tuple(bit^col[0] for bit in col)
        if any(cut):
            first.setdefault(cut,q)
    cuts = list(first)
    def count(pair):
        return len(set(zip(*pair)))
    best = max(combinations(cuts,2),key=count)
    return [first[c] for c in best],count(best)


def choose(rec,pool,answer):
    rec['ties'] = int((pool[:,0]==pool[0,0]).sum())
    if rec['ties']!=4:
        return
    branch(rec,pool,answer)
    start = clock()
    body = pool[:4,1:]
    slots = np.column_stack((body[:,:10],(body[:,10,None]>>np.arange(5))&1))
    score = sum(np.bincount(col)[col] for col in slots.T)
    tables = body[np.argsort(-score,kind='stable')].tolist()
    votes = [[predict(t,q) for q in range(511)] for t in tables]
    words,capacity = joint(votes)
    labels = [int(answer(q,j)) for j,q in enumerate(words)]
    winner = min(range(4),key=lambda i:sum(votes[i][q]!=y for q,y in zip(words,labels)))
    rec['joint'] = dict(words=words,labels=labels,model=tables[winner],
                        capacity=capacity,ns=clock()-start)


if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],21901,42,
            [i for i in range(189,219) if i!=199],None,pair_policy=choose)
