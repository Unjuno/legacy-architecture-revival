"""Compare fixed and adaptive second questions after a balanced split."""
from pathlib import Path
import sys
from time import perf_counter_ns as clock
import numpy as np
from acquisition import acquire
from r217 import choose


def branch(rec,pool,answer):
    choose(rec,pool,answer)
    if rec['ties']<3:
        return
    start = clock()
    body = pool[:rec['ties'],1:]
    slots = np.column_stack((body[:,:10],(body[:,10,None]>>np.arange(5))&1))
    score = sum(np.bincount(col)[col] for col in slots.T)
    body = body[np.argsort(-score,kind='stable')]
    states = np.zeros((len(body),511),np.uint8)
    idx = np.arange(len(body))[:,None]
    for depth in range(8):
        lo,hi = (1<<depth)-1,(2<<depth)-1
        for bit in (0,1):
            states[:,hi+bit:2*hi+1:2] = body[idx,2*states[:,lo:hi]+bit]
    votes = (body[:,10,None]>>states)&1
    first = votes[:,rec['target']['q']]
    split = []
    for bit in (0,1):
        sub = votes[first==bit]
        ones = sub.sum(0)
        split.append(np.minimum(ones,len(sub)-ones))
    fixed = int((split[0]+split[1]).argmax())
    label = rec['target']['y']
    adaptive = int(split[label].argmax()) if split[label].max() else fixed
    rec['prepare_ns'] = clock()-start
    for arm,q in [('fixed',fixed),('adaptive',adaptive)]:
        start = clock()
        y = int(answer(q,1))
        loss = (first!=label).astype(int)+(votes[:,q]!=y)
        winner = body[loss.argmin()].tobytes()
        rec[arm] = dict(q=q,y=y,model=list(winner),ns=clock()-start)


if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],21801,42,
            [i for i in range(189,218) if i!=199],None,pair_policy=branch)
