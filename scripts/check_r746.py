"""Independent separation test via covering pairs of confusable keys."""
from functools import lru_cache
from itertools import combinations
from r746 import orbits, BAGS, Path, sys, save

# Derive membership by deleting two positions, without using multiplicity masks.
sets = [set(combinations(b,3)) for b in BAGS]
keys = sorted(set.union(*sets))
assert len(keys)==35
keys_to_probes = [sum(1<<j for j,s in enumerate(sets) if k in s) for k in keys]
pairs = list(combinations(range(35),2))
separators = [keys_to_probes[a]^keys_to_probes[b] for a,b in pairs]
order = sorted(range(len(pairs)),key=lambda j:separators[j].bit_count())
covers = [sum(1<<i for i,j in enumerate(order) if separators[j]>>p&1) for p in range(126)]


def cover(todo,left,n):
    if not todo:
        return True
    # Remaining indistinguishable classes must each fit into 2**left codes.
    if 2*todo.bit_count()>n*((1<<left)-1):
        return False
    # Every solution must hit this specific unresolved pair.
    need = separators[order[(todo&-todo).bit_length()-1]]
    while need:
        bit = need&-need
        remaining = todo&~covers[bit.bit_length()-1]
        if cover(remaining,left-1,n):
            return True
        need ^= bit
    return False


@lru_cache(None)
def check(zero):
    if len(zero)>16:
        return True
    todo = sum(1<<i for i,j in enumerate(order) if pairs[j][0] in zero and pairs[j][1] in zero)
    return not cover(todo,4,len(zero))


if __name__=='__main__':
    reps,levels = orbits()
    for first in reps:
        seen = set.union(*(sets[i] for i in first))
        assert check(frozenset(i for i,k in enumerate(keys) if k not in seen))
    report = dict(checked=len(reps),distinct=check.cache_info().misses,levels=levels)
    print(report)
    save(Path(sys.argv[1])/'verification.json',report)
