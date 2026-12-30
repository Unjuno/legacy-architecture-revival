"""R841 graph grammar. Unknown cross edges are None, all triples sorted."""
from itertools import combinations, combinations_with_replacement


def grammar(n):
    edges = list(combinations(range(n),2))
    index = {e:i for i,e in enumerate(edges)}
    incident = [[i for i,e in enumerate(edges) if u in e] for u in range(n)]
    rules = {}
    for q in combinations_with_replacement(range(n),3):
        cross = tuple(dict.fromkeys(index[e] for e in combinations(q,2) if e in index))
        u = q[1] if q[0]==q[1] or q[1]==q[2] else None
        rest = () if u is None else tuple(i for i in incident[u] if i not in cross)
        rules[q] = cross,rest
    return rules


def eager(x,h,q,read,rules,support):
    x = x.copy()
    if support:
        h = {i for t in q for group in rules[t] for i in group if x[i] is None}
    for i in h:
        x[i] = read(i)
    mask = 0
    for j,t in enumerate(q):
        cross,rest = rules[t]
        if any(x[i] for i in cross) or sum(x[i] for i in rest)>=2:
            mask |= 1<<j
    return mask


def bounded(x,q,read,rules):
    x = x.copy()

    def reaches(indices,need):
        unknown = []
        for i in indices:
            if x[i] is None:
                unknown.append(i)
            elif x[i]:
                need -= 1
                if not need:
                    return True
        for j,i in enumerate(unknown):
            if len(unknown)-j<need:
                break
            x[i] = read(i)
            need -= x[i]
            if not need:
                return True
        return False

    mask = 0
    for j,t in enumerate(q):
        cross,rest = rules[t]
        if (cross and reaches(cross,1)) or (rest and reaches(rest,2)):
            mask |= 1<<j
    return mask
