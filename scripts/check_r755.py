"""Independent integer proof and exhaustive policy execution."""
import json
import sys
from itertools import combinations, combinations_with_replacement
from pathlib import Path

keys = list(combinations_with_replacement(range(5), 3))
hits = [set(combinations(b, 3)) for b in combinations_with_replacement(range(5), 5)]
weights = {1: (12,8), 2: (8,4), 3: (2,1)}


def certify():
    total = sum(weights[len(set(k))][0] for k in keys)
    cost = max(sum(weights[len(set(k))][1] for k in bag) for bag in hits)
    for base, step in weights.values():
        for n in range(13):
            assert base-step*n <= 4*([4,1]+[0]*11)[n]
    assert total-12*cost == 36 > 4*8
    assert max(sum(len(set(k)) < 3 for k in bag) for bag in hits) <= 4
    assert max(sum(2 if len(set(k)) == 1 else int(len(set(k)) == 2)
                   for k in bag) for bag in hits) <= 4
    assert 5*3+20*2-11*4 > 8


def execute(tree, key, flip, limit):
    depth = 0
    while type(tree) is list:
        i, no, yes = tree
        assert type(i) is int and 0 <= i < len(hits) and depth < limit
        tree = yes if (key in hits[i]) ^ (flip == depth) else no
        depth += 1
    assert type(tree) is int and tree == keys.index(key)
    return depth


if __name__ == '__main__':
    certify()
    root = Path(sys.argv[1])
    rows = {}
    for n in range(753,758):
        for path in sorted((root/f'r{n}').glob('*.jsonl')):
            for line in path.read_text().splitlines():
                r = json.loads(line)
                if r['status'] != 'PASS':
                    continue
                limit = r['depth']
                depths = [[execute(r['tree'], k, f, limit) for f in range(-1,limit)] for k in keys]
                rows[str(path.relative_to(root))] = depths
                print(path, max(map(max,depths)), sum(d[0] for d in depths), len(depths)*(limit+1))
    assert 'r753/greedy.jsonl' in rows
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(rows),file=f)
