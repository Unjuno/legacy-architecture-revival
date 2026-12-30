"""One-lie decision tree synthesis, no external dependencies."""
from functools import cache
from time import perf_counter
import json
import sys
from pathlib import Path
from r752 import keys, bags, Counter

masks = [sum(1 << i for i, k in enumerate(keys) if Counter(k) <= Counter(b)) for b in bags]
full = (1 << len(keys)) - 1


def build(depth, greedy, reject=None, spine=(), *, cap=200000, clean=False):
    start = perf_counter()
    states = 0
    prefix = [(full,0)]
    for i in spine:
        a,b = prefix[-1]
        prefix.append((a & ~masks[i], (b & ~masks[i]) | (a & masks[i])))

    @cache
    def solve(a, b, d):
        nonlocal states
        states += 1
        if states > cap:
            raise TimeoutError
        if (a | b).bit_count() == 1:
            return (a | b).bit_length()-1
        weight = (d+1)*a.bit_count()+b.bit_count()
        if reject and reject(a, b, d):
            return None
        if weight > 1 << d:
            return None
        options = {}
        for i, m in enumerate(masks):
            if depth-d < len(spine) and (a,b)==prefix[depth-d] and i != spine[depth-d]:
                continue
            # The heavier child goes first. Complementary partitions are equivalent.
            yes = (a & m, (b & m) | (a & ~m))
            no = (a & ~m, (b & ~m) | (a & m))
            if no < yes:
                no, yes = yes, no
            if (no, yes) in options:
                continue
            w = d*no[0].bit_count()+no[1].bit_count()
            worst = max(w, weight-w)
            if worst <= 1 << (d-1):
                options[no, yes] = (worst, i, w*2 >= weight, no[0] == a & ~m and no[1] == (b & ~m) | (a & m))
        def priority(item):
            children, default = item
            if not clean:
                return default
            return (max(c.bit_count() for c, _ in children),
                    max((s.bit_count() for c, s in children if c), default=0), default)

        for (x, y), (_, i, x_first, x_negative) in sorted(options.items(), key=priority):
            if not x_first:
                x, y = y, x
                x_negative = not x_negative
            left = solve(*x, d-1)
            if left is not None:
                right = solve(*y, d-1)
                if right is not None:
                    return [i, left, right] if x_negative else [i, right, left]
            if greedy:
                break
        return None

    try:
        tree = solve(full, 0, depth)
        status = 'PASS' if tree is not None else 'MISS' if greedy else 'FAIL'
    except TimeoutError:
        tree, status = None, 'UNCERTAIN'
    solve.cache_clear()
    return dict(depth=depth, states=states, seconds=perf_counter()-start, status=status), tree


if __name__ == '__main__':
    root = Path(sys.argv[1])
    for method in ['greedy', 'search']:
        with (root/f'{method}.jsonl').open('x') as f:
            for depth in range(11, 27):
                record, tree = build(depth, method == 'greedy')
                print(method, record, flush=True)
                print(json.dumps(dict(record, tree=tree)), file=f, flush=True)
                if tree is not None:
                    break
