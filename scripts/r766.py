"""Canonical failed negative states via all 120 label permutations."""
from itertools import permutations
from r765 import keys, run, dp, sizes, Path, sys, json

maps = [bytes(keys.index(tuple(sorted(p[j] for j in k))) for k in keys)
        for p in permutations(range(5))]


def canonical(a,b):
    colors = bytes(2 if a>>i&1 else b>>i&1 for i in range(35))
    return min(bytes(map(colors.__getitem__,perm)) for perm in maps)


if __name__ == '__main__':
    dp(sizes,(0,0,0),16)
    with Path(sys.argv[1]).open('x') as f:
        for target in range(242,245):
            row = run(target,canonical)
            print(target,row['status'],row['states'],flush=True)
            print(json.dumps(row),file=f,flush=True)
            if row['status']=='PASS':
                break
