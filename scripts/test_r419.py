"""Exercise the emitted byte policies on complete and boundary-case traces."""
from functools import lru_cache
import gzip
from itertools import product
import json
from pathlib import Path
import random
import sys


def execute(slots,n,respond):
    j = errors = 0
    while errors<2 and j-errors<n-1:
        index = 0 if j==0 else len(slots)-1 if j==n-1 else 2*j-1+errors
        k = slots[index]
        assert 1<=k<=n-j
        replies = respond(j,k)
        assert len(replies)==k and all(y in (0,1) for y in replies)
        errors += sum(replies)
        j += k
    return errors>=2


@lru_cache(None)
def traces(n):
    if n==10:
        return list(product((0,1),repeat=10))
    rng = random.Random(419+n)
    return [[int(j in where) for j in range(n)] for where in
            [(),(0,),(n-1,),(0,1),(0,n-1),(n-2,n-1)]]+[
                [int(rng.random()<p) for _ in range(n)] for p in (.01,.1,.3) for _ in range(8)]


if __name__=='__main__':
    root = Path(sys.argv[1])
    seen = set()
    counts = {}
    with gzip.open(root/'tasks.jsonl.gz') as src:
        for row in map(json.loads,src):
            n = row['n']
            for arm in 'DT':
                slots = bytes(row[arm])
                if slots in seen:
                    continue
                seen.add(slots)
                for flags in traces(n):
                    assert execute(slots,n,lambda j,k:flags[j:j+k])==(sum(flags)>=2)
                counts[n] = counts.get(n,0)+len(traces(n))
    with (root/'execution.json').open('x') as out:
        print(json.dumps(dict(unique=len(seen),runs=counts),indent=2),file=out)
