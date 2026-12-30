"""Lower bound by the negative path, upper bound by an executable tree."""
from itertools import combinations
from functools import lru_cache
from collections import Counter
from r747 import BAGS, FIRST, attempt, orbits, Path, sys, save

ACTIVE = [frozenset(combinations(b,3)) for b in BAGS]
KEYS = frozenset().union(*ACTIVE)


@lru_cache(None)
def feasible(keys,d):
    if len(keys)<=1:
        return True
    if len(keys)>2**d:
        return False
    for probe in ACTIVE:
        yes = keys & probe
        if not yes or len(yes)==len(keys):
            continue
        no = keys-yes
        if max(len(no),len(yes))>2**(d-1):
            continue
        if feasible(yes,d-1) and feasible(no,d-1):
            return True
    return False


def run():
    reps,levels = orbits()
    hist = Counter()
    possible = []
    for first in sorted(reps):
        left = KEYS.difference(*(ACTIVE[i] for i in first))
        hist[len(left)] += 1
        if feasible(frozenset(left),4):
            possible.append(list(first))
    assert sum(hist.values())==len(reps)
    lower = not possible and min(hist)>0
    bound = None
    for d in range(5,10):
        for first in [FIRST]+sorted(reps):
            witness = attempt(first,d)
            if witness['status']=='PASS':
                bound = d+4
                break
        if bound:
            break
    return dict(status='PASS' if lower and bound==9 else 'UNCERTAIN',
                levels=levels,hist={str(k):v for k,v in sorted(hist.items())},
                feasible_count=len(possible),example=possible[:1],lower=lower,
                upper=bound,witness=witness)


if __name__=='__main__':
    result = run()
    print({k:v for k,v in result.items() if k!='witness'},result['witness']['first'])
    save(Path(sys.argv[1])/'report.json',result)
