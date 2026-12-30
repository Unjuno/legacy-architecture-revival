"""Enumerate the best noiseless partition in each first-answer class."""
from itertools import combinations
from collections import defaultdict, Counter
from math import comb
from r743 import BAGS, KEYS, FIRST, compile_triple, Path, save, sys


def optimize(ids):
    full = (1<<len(ids))-1
    representatives = {}
    for j,bag in enumerate(BAGS):
        mask = sum(1<<i for i,k in enumerate(ids) if Counter(KEYS[k])<=Counter(bag))
        canonical = min(mask,full^mask)
        if canonical:
            representatives.setdefault(canonical,j)
    # Refinement never merges cells, so maximum width suffices.
    width = min(4,len(representatives))
    best,visited = 0,0
    for probes in combinations(representatives,width):
        visited += 1
        cells = [full]
        for mask in probes:
            cells = [part for c in cells for part in (c&mask,c&~mask) if part]
        if len(cells)>best:
            best = len(cells)
            choices = [representatives[p] for p in probes]+[0]*(4-width)
    assert visited==comb(len(representatives),width)
    return dict(ids=ids,partitions=len(representatives),visited=visited,best=best,choices=choices)


def run():
    groups = defaultdict(list)
    for k in range(len(KEYS)):
        bits = ''.join(str(int(bool(compile_triple(k)(BAGS[i])))) for i in FIRST)
        groups[bits].append(k)
    rows = {}
    for bits,ids in sorted(groups.items()):
        row = optimize(ids)
        codes = [''.join(str(int(bool(compile_triple(k)(BAGS[i])))) for i in row['choices'])
                 for k in ids]
        assert len(set(codes))==row['best']
        rows[bits] = dict(row,codes=codes)
    total = sum(r['best'] for r in rows.values())
    return dict(rows=rows,total=total,status='PASS' if total<35 else 'FAIL')


if __name__=='__main__':
    report = run()
    print(report['total'],report['rows']['0000'])
    save(Path(sys.argv[1])/'report.json',report)
