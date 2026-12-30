"""Relax shared labels while retaining exact probe class incidences."""
from itertools import product
from r754 import groups
from r760 import relaxed, masks, cache, Path, json, sys
from math import inf

sizes = tuple(g.bit_count() for g in groups)
types = sorted({tuple((g&m).bit_count() for g in groups) for m in masks})


@cache
def moves(n,a,b,h):
    return [(a-i,b+i-j) for i in range(min(a,h)+1)
            for j in range(max(0,h-i-(n-a-b)),min(b,h-i)+1)]


@cache
def dp(a,b,d):
    na,nb = sum(a),sum(b)
    if na+nb <= 1:
        return 0, ()
    if d == 3:
        return relaxed(na,nb,d), ()
    if (d+1)*na+nb > 2**d or sum(x*y for x,y in zip(a+b,(12,8,2,4,4,1))) > 32+17*(d-3):
        return inf, ()
    best = (inf, ())
    for t in types:
        for step in product(*(moves(*args) for args in zip(sizes,a,b,t))):
            x,y = zip(*step)
            # Newly spent move from clean to spent on the negative side.
            p = na-sum(x)
            q = nb+p-sum(y)+sum(x)
            tail, path = dp(x,y,d-1)
            if tail < inf:
                best = min(best,(na+relaxed(p,q,d-1)+tail, ((t,x,y),)+path))
    return best


if __name__ == '__main__':
    cost,path = dp(sizes,(0,0,0),16)
    print(cost,dp.cache_info())
    with Path(sys.argv[1]).open('x') as f:
        print(json.dumps(dict(cost=cost,path=path),allow_nan=False),file=f)
