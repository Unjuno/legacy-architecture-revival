"""Enumerate fixed-size fibers and check every positive conjunction up to r."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import sys
from r665 import save


def check(r):
    banks = [set(),set()]
    for bits in product(range(2),repeat=r+1):
        banks[sum(bits)%2].add(tuple(2*i+b for i,b in enumerate(bits)))
    counts = []
    for bank in banks:
        assert len(bank)==2**r
        counts.append(Counter(c for s in bank for k in range(r+1) for c in combinations(s,k)))
    assert counts[0]==counts[1] and banks[0].isdisjoint(banks[1])
    selector = tuple(range(0,2*r+2,2))
    assert [selector in b for b in banks]==[True,False]
    for s in banks[0]|banks[1]:
        assert len(s)==r+1
        assert [s in b for b in banks]==[sum(s)%2==t for t in (0,1)]
    return dict(order=r,size=r+1,positive_counts=len(counts[0]),
                shared_denominator=len(banks[0]|banks[1]),informed_denominator=len(banks[0]))


if __name__=='__main__':
    save(Path(sys.argv[1]),[check(r) for r in range(1,10)])
