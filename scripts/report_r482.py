"""Verify equivariance and compute targetwise risk and a worst pair law."""
from functools import lru_cache
import gzip
import itertools as it
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
base = gzip.open('results/r481/out.gz','rb').read()
raw = gzip.open(root/'out.gz','rb').read()
assert len(raw)==48*len(base)==48*48*1024
seen = [set() for _ in orders]
for k,(perm,d) in enumerate(orders):
    mapping = [0]
    for p,s in orders:
        axes = tuple(perm.index(i) for i in p)
        signs = tuple(a*d[b] for a,b in zip(s,axes))
        mapping.append(1+orders.index((axes,signs)))
    assert sorted(mapping)==list(range(49))
    table = bytes(mapping)+bytes(207)
    for i,j in enumerate(mapping[1:]):
        seen[i].add(j)
        offset = (48*k+i)*1024
        assert raw[offset:offset+1024].translate(table)==base[(j-1)*1024:j*1024]
assert all(len(s)==48 for s in seen)


def pair(i,j):
    return (1<<i)|(1<<j)


def cost(i,j):
    return sum(base[t*1024+pair(i,j)]!=0 for t in range(48))


matrix = [[cost(i,j) if i!=j else -10000 for j in range(10)] for i in range(10)]
for t in range(48):
    assert base[t*1024]==t+1
    assert all(base[t*1024+pair(i,j)]!=t+1 for i,j in it.combinations(range(10),2))


@lru_cache(None)
def best(used):
    i = used.bit_count()
    if i==10:
        return 0,()
    options = []
    for j in range(10):
        if i!=j and not used>>j&1:
            value,path = best(used|1<<j)
            options.append((value+matrix[i][j],(j,)+path))
    return max(options,default=(-10000,()))


value,path = best(0)
assert sorted(path)==list(range(10)) and all(i!=j for i,j in enumerate(path))
laws = {'iid':[(m,19**(10-m.bit_count())) for m in range(1024)]}
for lag in range(1,6):
    laws[f'lag{lag}'] = [(0,30)]+[(pair(i,(i+lag)%10),1) for i in range(10)]
laws['worst'] = [(0,30)]+[(pair(i,j),1) for i,j in enumerate(path)]
out = {}
for law,items in laws.items():
    den = sum(w for m,w in items)
    assert all(20*sum(w for m,w in items if m>>j&1)==den for j in range(10))
    report = out[law] = {}
    for name,blob,reps in [('base',base,1),('balanced',raw,48)]:
        counts = []
        for t in range(48):
            row = [0,0,0]
            for k in range(reps):
                offset = (48*k+t)*1024
                for m,w in items:
                    a = blob[offset+m]
                    row[2 if a==0 else int(a!=t+1)] += w
            counts.append(row)
        if reps==48:
            assert all(row==counts[0] for row in counts)
            assert counts[0]==list(map(sum,zip(*report['base']['counts'])))
            if law=='worst':
                assert counts[0][1]==value
        report[name] = dict(min_correct=min(c/(den*reps) for c,e,h in counts),
                            max_error=max(e/(c+e) for c,e,h in counts),
                            over=sum(99*e>c for c,e,h in counts),
                            status='PASS' if all(99*e<=c and 5*c>=3*den*reps for c,e,h in counts) else 'FAIL',
                            counts=counts)
        print(law,name,{k:v for k,v in report[name].items() if k!='counts'})
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(pair_costs=matrix,assignment=path,value=value,laws=out),indent=2),file=f)
