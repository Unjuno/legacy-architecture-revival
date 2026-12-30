"""Bottom-up cost certificate independent of synthesis masks and recursion."""
from functools import cache
from math import inf
from check_r755 import hits, keys, execute, Path, json, sys


@cache
def free(n, spent, depth):
    if n+spent <= 1:
        return 0
    if not depth or n+spent > 2**depth:
        return inf
    if not n:
        return 0
    best = inf
    for p in range(n+1):
        for q in range(spent+1):
            if p+q in (0,n+spent):
                continue  # constant tests can be omitted
            best = min(best, n+free(p,q+n-p,depth-1)+free(n-p,spent-q+p,depth-1))
    return best


def check(root):
    ref = json.loads((root/'r757/search.jsonl').read_text().splitlines()[-1])
    ids = ref['spine'][:13]
    costs = {0:0}
    for subset in range(1,1<<13):
        slots = [i for i in range(13) if subset >> i & 1]
        counts = {k:sum(k in hits[ids[i]] for i in slots) for k in keys}
        clean = {k for k,c in counts.items() if c == 0}
        spent = {k for k,c in counts.items() if c == 1}
        assert len(clean | spent) > 1
        candidates = []
        for i in slots:
            bag = hits[ids[i]]
            # Before the last negative, singleton hits in that bag were clean.
            yes_clean = len(spent & bag)
            yes_spent = len(clean) + sum(counts[k] == 2 for k in bag)
            candidates.append(costs[subset ^ (1<<i)] + len(clean)+yes_clean
                              + free(yes_clean,yes_spent,16-len(slots)))
        costs[subset] = min(candidates)
    lower = costs[8191]+free(len(clean),len(spent),3)
    row = json.loads((root/'r761/search.jsonl').read_text().splitlines()[-1])
    node = row['tree']
    path = []
    for _ in ids:
        path.append(node[0])
        node = node[1]
    assert sorted(path) == sorted(ids)
    depths = [[execute(row['tree'],k,f,16) for f in range(-1,16)] for k in keys]
    assert depths == row['depths']
    assert lower == sum(d[0] for d in depths) == 245
    print('PASS',lower,len(costs),max(map(max,depths)))


if __name__ == '__main__':
    check(Path(sys.argv[1]))
