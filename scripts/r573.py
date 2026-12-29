"""Table-free dominance elimination with shared pair queries."""
from pathlib import Path
from itertools import combinations
import sys
from r572 import direct,run


def initial(chains=4):
    return [0 if i%2==0 else 1<<(i-1) for i in range(2*chains)]


def insert(pred,i,j):
    add = pred[i]|1<<i
    for k in range(len(pred)):
        if k==j or pred[k]>>j&1:
            pred[k] |= add


def cached(g,chains=4):
    scan = direct(g,chains)
    def decide(ask):
        pred = initial(chains)
        def compare(i,j):
            if pred[j]>>i&1:
                return True
            if pred[i]>>j&1:
                return False
            yes = ask(i,j)
            insert(pred,i,j) if yes else insert(pred,j,i)
            return yes
        return scan(compare)
    return decide


def fields(x):
    while x:
        b = x&-x
        yield b.bit_length()-1
        x ^= b


def step(live,pred,vote=True):
    lost = set()
    disputes = []
    for x,y in combinations(live,2):
        if x in lost or y in lost:
            continue
        diff = x^y
        minimal = sum(1<<i for i in fields(diff) if not pred[i]&diff)
        if not x&minimal:
            lost.add(x)
        elif not y&minimal:
            lost.add(y)
        else:
            disputes.append((x,y,minimal))
    live = [x for x in live if x not in lost]
    if len(live)==1:
        return live,None
    votes = {}
    for x,y,m in disputes:
        if x in lost or y in lost:
            continue
        for i in fields(x&m):
            for j in fields(y&m):
                pair = (min(i,j),max(i,j))
                votes[pair] = votes.get(pair,0)+1
        if not vote:
            break
    a,b = min(votes,key=lambda p:(-votes[p],p)) if vote else next(iter(votes))
    return live,(a,b)


def dominance(g,vote=True,chains=4):
    def decide(ask):
        pred = initial(chains)
        live = g
        while len(live)>1:
            live,pair = step(live,pred,vote)
            if pair is None:
                break
            a,b = pair
            insert(pred,a,b) if ask(a,b) else insert(pred,b,a)
        return live[0]
    return decide


extra = dict(cached=cached,first=lambda g:dominance(g,False),vote=dominance)


if __name__=='__main__':
    if sys.argv[2:]==['check']:
        from check_r572 import audit
        audit(Path(sys.argv[1]),573,extra)
    else:
        run(Path(sys.argv[1]),573,extra)
