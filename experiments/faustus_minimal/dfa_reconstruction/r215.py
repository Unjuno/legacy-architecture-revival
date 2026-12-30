"""Spend a single additional noisy answer only on two-way ties."""
from collections import deque
from pathlib import Path
import random
import sys
from time import perf_counter_ns as clock

from acquisition import acquire
from r212 import consensus


def separate(a,b):
    queue = deque([(0,0,0)])
    visited = set()
    while queue:
        i,j,q = queue.popleft()
        if (i,j) in visited:
            continue
        visited.add((i,j))
        if ((a[10]>>i)^(b[10]>>j))&1:
            assert q<511
            return q
        for bit in (0,1):
            queue.append((a[2*i+bit],b[2*j+bit],2*q+1+bit))
    raise ValueError('equivalent candidates')


def predict(t,q):
    state = 0
    for bit in bin(q+1)[3:]:
        state = t[2*state+int(bit)]
    return (t[10]>>state)&1


def choose(rec,pool,answer):
    start = clock()
    body = pool[pool[:,0]==pool[0,0],1:]
    first = int(consensus(body))
    model = body[first].tobytes()
    rec.update(base_ns=clock()-start,base=list(model),ties=len(body))
    if len(body)!=2:
        return
    assert first==0
    for name in ('target','random'):
        start = clock()
        a,b = body.tolist()
        q = separate(a,b) if name=='target' else random.Random(rec['key']+9000000).randrange(511)
        y = int(answer(q))
        index = int(predict(a,q)!=y and predict(b,q)==y)
        winner = body[index].tobytes()
        elapsed = clock()-start
        rec[name] = dict(q=q,y=y,index=index,model=list(winner),ns=elapsed)


if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],21501,41,
            [i for i in range(189,215) if i!=199],None,pair_policy=choose)
