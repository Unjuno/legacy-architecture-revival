"""Optimize the R757 witness without changing the probe multiset."""
from time import perf_counter
from r753 import build, masks, full, json, Path, sys
from r754 import reject
from check_r755 import execute, keys


def source():
    return json.loads(Path('results/r757/search.jsonl').read_text().splitlines()[-1])


def coverage(ids):
    remaining = list(ids)
    unseen = full
    while remaining:
        i = min(remaining, key=lambda j: (-(unseen & masks[j]).bit_count(), j))
        remaining.remove(i)
        unseen &= ~masks[i]
        yield i


def evaluate(order, clean, greedy=False):
    stats, tree = build(16, greedy, reject, order, cap=5000, clean=clean)
    if stats['status'] == 'FAIL':
        stats['status'] = 'SPINE_FAIL'
    stats.update(order=order, clean=clean, tree=tree)
    if tree is not None:
        start = perf_counter()
        depths = [[execute(tree,k,f,16) for f in range(-1,16)] for k in keys]
        stats.update(replay_s=perf_counter()-start, depths=depths,
                     total=sum(row[0] for row in depths))
    return stats


if __name__ == '__main__':
    ref = source()
    ids = ref['spine'][:13]
    with Path(sys.argv[1]).open('x') as f:
        for order in [ids, list(coverage(ids))]:
            for clean in [False, True]:
                row = evaluate(order, clean)
                if order == ids and not clean:
                    assert row['tree'] == ref['tree']
                print(row['status'], row.get('total'), row['seconds'])
                print(json.dumps(row), file=f)
