"""Cost-aware ordered query trees for recovering two positions per anchor."""
from functools import lru_cache
from pathlib import Path
import sys
from r665 import save


@lru_cache(None)
def tree(costs):
    if len(costs)==1:
        return costs[0],0
    return min((1+max(tree(costs[:i])[0],tree(costs[i:])[0]),i)
               for i in range(1,len(costs)))


def locate(costs,hit):
    start = 0
    while len(costs)>1:
        split = tree(costs)[1]
        if hit(start+split):
            costs = costs[:split]
        else:
            start += split
            costs = costs[split:]
    return start


def pair_costs(n):
    return tuple((n-2-i).bit_length() for i in range(n-1))


COSTS = tuple(tree(pair_costs(j))[0]+tree(pair_costs(15-j))[0] for j in range(2,14))


def recover(ask):
    j = 2+locate(COSTS,lambda end: ask((1<<(end+2))-1))
    low = (1<<j)-1
    high = low|(1<<j)
    result = 1<<j
    for start,n in [(0,j),(j+1,15-j)]:
        def test(begin,end):
            group = ((1<<end)-(1<<begin))<<start
            return not ask(high^group) if start==0 else ask(low|group)
        first = locate(pair_costs(n),lambda end: test(0,end))
        second = first+1+locate((0,)*(n-first-1),lambda end: test(first+1,first+1+end))
        result |= (1<<(start+first))|(1<<(start+second))
    return result


def trial(mask,flip,protected):
    calls = 0
    spent = False
    def raw(x):
        nonlocal calls
        calls += 1
        return ((x&mask).bit_count()>=3) != (calls==flip)
    def ask(x):
        nonlocal spent
        a = raw(x)
        if not protected or spent or a==raw(x):
            return a
        spent = True
        return raw(x)
    pred = recover(ask)
    return [pred,calls]


if __name__=='__main__':
    runs = [[m,[[trial(m,f,p) for f in range(33)] for p in (False,True)]]
            for m in range(1<<16) if m.bit_count()==5]
    save(Path(sys.argv[1]),dict(depth=tree(COSTS)[0],runs=runs))
