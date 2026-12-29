"""Two-query capacity certificate for five-of-fourteen acquisition."""
from collections import Counter
from itertools import product
from math import comb
from pathlib import Path
import sys
from r665 import save


def joint(s,t,h,rules):
    sizes = [h,s-h,t-h,14-s-t+h]
    counts = Counter()
    for a,b,c in product(range(6),repeat=3):
        d = 5-a-b-c
        if d<0:
            continue
        weight = comb(h,a)*comb(s-h,b)*comb(t-h,c)*comb(sizes[-1],d)
        counts[a+b>=3,a+c>=3] += weight
    x = (1<<s)-1
    y = ((1<<h)-1)|(((1<<(t-h))-1)<<s)
    direct = Counter(((x&m).bit_count()>=3,(y&m).bit_count()>=3) for m in rules)
    assert direct==counts and len(rules)==2002
    return counts


def census():
    rules = [m for m in range(1<<14) if m.bit_count()==5]
    report = {}
    possible = []
    for s in range(15):
        hits = sum(((1<<s)-1&m).bit_count()>=3 for m in rules)
        first = [15*n+len(rules)-n for n in (len(rules)-hits,hits)]
        rows = []
        for t in range(15):
            for h in range(max(0,s+t-14),min(s,t)+1):
                if (t==s==h) or (s+t==14 and h==0):
                    continue
                counts = joint(s,t,h,rules)
                loads = [[14*counts[a,b]+counts[1-a,b]+counts[a,1-b] for b in (0,1)] for a in (0,1)]
                assert list(map(sum,loads))==first
                rows.append(dict(t=t,h=h,loads=loads))
        best = [min(max(r['loads'][a]) for r in rows) for a in (0,1)]
        report[str(s)] = dict(first=first,best=best,rows=rows)
        if max(first)<=2**14 and max(best)<=2**13:
            possible.append(s)
        print(s,first,best)
    return dict(status='UNCERTAIN' if possible else 'PASS',possible=possible,report=report)


if __name__=='__main__':
    save(Path(sys.argv[1]),census())
