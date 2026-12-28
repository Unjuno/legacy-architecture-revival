"""Post hoc exact conditional distribution for the registered discrete bootstrap."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys


def distribution(d):
    # Count all 8**24 ordered draws without enumerating their Cartesian product.
    counts = {0:1}
    for offset in (0,128,256):
        values = Counter(sum(d[i:i+16]) for i in range(offset,offset+128,16))
        for _ in range(8):
            updated = Counter()
            for k,multiplicity in counts.items():
                for v,n in values.items():
                    updated[k+v] += multiplicity*n
            counts = updated
    assert sum(counts.values())==8**24
    return counts


def report(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        rows = list(map(json.loads,src))
    out = {}
    for a,b in ('RX','KG','GT'):
        counts = distribution([int(r[a]['exact'])-int(r[b]['exact']) for r in rows])
        total = sum(counts.values())
        def quantile(n):
            cumulative = 0
            for k in sorted(counts):
                cumulative += counts[k]
                if cumulative*1000 >= n*total:
                    return k/384
        out[a+'-'+b] = dict(lo=quantile(8),hi=quantile(992),
                             fraction_at_least_margin=sum(v for k,v in counts.items() if k>=20)/total)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
