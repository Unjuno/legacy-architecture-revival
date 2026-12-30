"""Independent set-based audit. Costs are integer clean questions."""
from itertools import product, permutations
from functools import cache
from math import inf
from time import perf_counter
from check_r761 import free, check, hits, keys, Path, json, sys
from check_r755 import certify

universe = frozenset(keys)
parts = [frozenset(k for k in keys if len(set(k)) == i) for i in (1,2,3)]
queries = [frozenset(h) for h in hits]


@cache
def profile(group):
    return tuple(len(group & p) for p in parts)


patterns = set(map(profile,queries))


@cache
def choices(n,u,v,h):
    return [(u-i,v+i-j) for i in range(h+1) for j in range(h-i+1)
            if i <= u and j <= v and h-i-j <= n-u-v]


@cache
def abstract(x,y,z,d):
    a,b = x[0]+y[0]+z[0],x[1]+y[1]+z[1]
    if d <= 3 or a+b <= 1:
        return free(a,b,d)
    if 12*x[0]+4*x[1]+8*y[0]+4*y[1]+2*z[0]+z[1] > 32+17*(d-3):
        return inf
    cost = inf
    for i,j,k in patterns:
        for p,q,r in product(choices(5,*x,i),choices(20,*y,j),choices(10,*z,k)):
            tail = abstract(p,q,r,d-1)
            if tail < cost:
                pos = free(a-p[0]-q[0]-r[0],a+b-p[1]-q[1]-r[1],d-1)
                cost = min(cost,a+tail+pos)
    return cost


renamings = [bytes(keys.index(tuple(sorted(perm[t] for t in k))) for k in keys)
             for perm in permutations(range(5))]


def signature(a,b):
    code = bytes(1 if k in a else 2 if k in b else 0 for k in keys)
    return max(bytes(map(code.__getitem__,perm)) for perm in renamings)


memo = {}


def possible(a,b,d,price,main):
    if len(a)+len(b) <= 1:
        return True
    if d == 0 or price < len(a):
        return False
    key = (signature(a,b) if main else (a,b),d,price)
    if key in memo:
        return memo[key]
    if len(memo) >= 300000:
        raise TimeoutError
    memo[key] = False
    rem = price-len(a)
    options = []
    for h in queries:
        u,v = a-h,(b-h)|(a&h)
        m = abstract(*zip(profile(u),profile(v)),d-1) if main else free(len(u),len(v),d-1)
        if m > rem:
            continue
        w,t = a&h,(b&h)|(a-h)
        n = free(len(w),len(t),d-1)
        if m+n > rem:
            continue
        options.append((m+n,max(len(u)+len(v),len(w)+len(t)),m,n,u,v,w,t))
    if ordered:
        options.sort(key=lambda option: option[:2])
    for _,_,m,n,u,v,w,t in options:
        for allowance in range(n,rem-m+1):
            if not possible(w,t,d-1,allowance,False):
                continue
            if possible(u,v,d-1,rem-allowance,main and d>4):
                memo[key] = True
                return True
            if ordered:
                break
    return False


if __name__ == '__main__':
    ordered = '--ordered' in sys.argv
    start = perf_counter()
    certify()
    check(Path('results'))
    cost = abstract((5,0),(20,0),(10,0),16)
    assert cost == 239
    print('abstract',cost,perf_counter()-start,flush=True)
    result = possible(universe,frozenset(),16,244,True)
    assert not result
    report = dict(cost=cost,feasible244=result,states=len(memo),seconds=perf_counter()-start)
    print(report)
    with Path(sys.argv[1]).open('x') as f:
        print(json.dumps(report),file=f)
