"""Compile the finite observation alphabet, retaining posterior ties."""
from itertools import combinations


def compile_probes(p):
    cache = {}
    for columns in combinations(range(5),3):
        for k in range(1,7):
            row = tuple((1 if d+1>=k else -1) if d in columns else 0 for d in range(5))
            cache.setdefault(row,[]).append(k)
    noise = (1-p)/6
    for row,opts in cache.items():
        n = len(opts)
        factors = tuple(n*noise+p*(i in opts) for i in range(1,7))
        cache[row] = opts,factors,opts[(n-1)//2],n/6
    return cache


def infer(z,p,cache,switch):
    rows = [cache[tuple(row)] for row in z]
    weights = [1.]*6
    null = 6.
    for _,f,_,prob in rows:
        null *= prob
        for j in range(6):
            weights[j] *= f[j]
    total = sum(weights)
    if switch and total<=null:
        return [r[2] for r in rows],False
    result = []
    for opts,f,mid,_ in rows:
        if len(opts)==1:
            result.append(mid)
            continue
        rest = [w/v for w,v in zip(weights,f)]
        floor = sum(rest)*((1-p)/6)
        mass = 0.
        for k in opts:
            mass += floor+p*rest[k-1]
            if 2*mass>=total*(1-1e-12):
                result.append(k)
                break
    return result,True if switch else None
