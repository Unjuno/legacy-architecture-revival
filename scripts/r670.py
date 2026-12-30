"""Independent set-based construction and inclusion checks for R669–670."""
from itertools import combinations
from collections import Counter
from pathlib import Path
import sys
from r665 import save
from r669 import study


def subsets(universe):
    for n in range(len(universe)+1):
        yield from map(frozenset, combinations(universe,n))


def check(r):
    common = tuple(range(r))
    c,d = r,r+1
    weights, moments, histograms, actions, bit = [],[],[],[],[]
    for t in (0,1):
        w = Counter([frozenset([c]),frozenset([d])])
        for s in subsets(common):
            w[s] += 1
            w[s | {c if len(s)%2!=t else d}] += 1
        assert sum(w.values())==2**(r+1)+2
        weights.append(w)
        counts = Counter()
        hist = Counter()
        for s,n in w.items():
            hist[len(s)] += n
            for u in subsets(tuple(s)):
                if len(u)<=r:
                    counts[u] += n
        moments.append(counts)
        histograms.append(hist)
        bit.append(w[frozenset(common+(c,))])
        modes = [s for s,n in w.items() if n==2]
        assert max(w.values())==2 and len(modes)==1
        actions.append(sorted(modes[0]))
    assert moments[0]==moments[1] and histograms[0]==histograms[1]
    assert bit[0]!=bit[1] and actions==[[d],[c]]
    pooled = weights[0]+weights[1]
    assert max(pooled.values())==3
    if r==2:
        for w,ref in zip(weights,study()['weights']):
            assert [w[frozenset(i for i in range(4) if j>>i&1)] for j in range(16)]==ref
    return dict(order=r,actions=actions,bit=bit,nonzero_moments=len(moments[0]),
                gap_denominator=sum(pooled.values()))


if __name__=='__main__':
    save(Path(sys.argv[1]),[check(r) for r in range(1,11)])
