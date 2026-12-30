"""Fixed graph, degree probes. One decision per repeated type and graph."""
from itertools import combinations

edges = list(combinations(range(12),2))


def resolve(z,x,q,read,method,predict):
    degree = [0]*12
    active = set()
    for e,bit in zip(edges,x):
        if bit:
            active.add(e)
            for u in e:
                degree[u] += 1
    result = 0
    pending = {}
    for j,(a,b,c) in enumerate(q):
        if (a,b) in active or (a,c) in active or (b,c) in active:
            result |= 1<<j
        elif a==b or b==c:
            pending[b] = pending.get(b,0) | (1<<j)
    unknown = {}
    for u,mask in pending.items():
        d = degree[u]
        if d>=6 or 1 in z[u][:d]:
            result |= mask
        elif d and -1 not in z[u][d-1:]:
            unknown[u] = mask
    if not unknown:
        return result
    candidates = () if method=='exact' else predict(z)
    for u,mask in unknown.items():
        d = degree[u]
        if not candidates or (len(candidates)==2 and
                              (d>=candidates[0][u])!=(d>=candidates[1][u])):
            hit = read(u,d)
        else:
            hit = d>=candidates[0][u]
        if hit:
            result |= mask
    return result
