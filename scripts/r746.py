"""Enumerate orbits of probe sets under the full marker permutation group."""
from itertools import permutations
from math import comb
from r745 import BAGS, MASKS, FULL, split, separate, compile_triple, Path, sys, save


def orbits():
    lookup = {b:i for i,b in enumerate(BAGS)}
    maps = [[lookup[tuple(sorted(p[j] for j in b))] for b in BAGS]
            for p in permutations(range(5))]
    reps = {()}
    levels = []
    for depth in range(1,5):
        candidates = {tuple(sorted((*r,i))) for r in reps for i in range(126) if i not in r}
        reps = set()
        covered = 0
        while candidates:
            r = candidates.pop()
            orbit = {tuple(sorted(m[i] for i in r)) for m in maps}
            candidates.difference_update(orbit)
            reps.add(min(orbit))
            covered += len(orbit)
        assert covered==comb(126,depth)
        levels.append([len(reps),covered])
        print(levels[-1],flush=True)
    return reps,levels


def run():
    reps,levels = orbits()
    rejected = 0
    for trial,first in enumerate(sorted(reps),1):
        zero = FULL
        for i in first:
            zero &= ~MASKS[i]
        if zero and separate(zero) is None:
            rejected += 1
            continue
        cells = (FULL,)
        for i in first:
            cells = split(cells,MASKS[i])
        if any(separate(c) is None for c in cells):
            continue
        second,codes = {},[]
        for k in range(35):
            rule = compile_triple(k)
            def answers(ids):
                return ''.join(str(int(bool(rule(BAGS[i])))) for i in ids)
            bits = answers(first)
            choice = separate(next(c for c in cells if (c>>k)&1))
            assert second.setdefault(bits,choice)==choice
            codes.append(bits+answers(choice))
        assert len(set(codes))==35
        return dict(status='PASS',levels=levels,trial=trial,first=list(first),second=second,codes=codes)
    return dict(status='FAIL',levels=levels,rejected_by_zero=rejected)


if __name__=='__main__':
    report = run()
    print(report)
    save(Path(sys.argv[1])/'report.json',report)
