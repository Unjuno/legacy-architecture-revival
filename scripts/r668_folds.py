"""Cache the ten pair-exclusion ridge solves locally for nested gate training."""
from itertools import combinations
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
import numpy as np
from r660 import pools, sparse, ridge


def build(cache, out):
    init, _, short, long = pools(cache)
    rows = init+short+long
    names = sorted({k for r in rows for k in r['labels']})
    y = np.array([[int(k in r['labels']) for k in names] for r in rows])
    x, _, _ = sparse(rows, rows[:1], True)
    k = (x@x.T).toarray()
    groups = sorted({r['subject'] for r in rows})
    random.Random(66000).shuffle(groups)
    fold = np.array([groups.index(r['subject'])%5 for r in rows])
    result = dict(fold=fold, y=y)
    costs = []
    for i,j in combinations(range(5),2):
        start = now()
        held = (fold==i)|(fold==j)
        scores,_ = ridge(k[~held][:,~held],k[held][:,~held],y[~held])
        costs.append(now()-start)
        for outer,inner in [(i,j),(j,i)]:
            result[f'f{outer}{inner}'] = scores[fold[held]==inner]
    with out.open('xb') as f:
        np.savez(f, costs=costs, **result)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
