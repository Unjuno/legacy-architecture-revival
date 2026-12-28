"""Standard library checks of R478 mass files and R479 path witnesses."""
from fractions import Fraction
import gzip
import itertools as it
import json
import math
from pathlib import Path
import struct

orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
patterns = list(it.product((-1,0,1),repeat=3))[:13]


def masses(xs,ys):
    def score(p,d):
        return 19**sum(int(next(x[j]*s for j,s in zip(p,d) if x[j])>0)==y
                       for x,y in zip(xs,ys))
    return [score(p,d) for p,d in orders]


for n in range(6,12):
    root = Path('results/r478')
    row = json.loads((root/f'{n}.json').read_text())
    with gzip.open(root/f'{n}.i64.gz','rb') as f:
        raw = f.read()
    vals = [x for x, in struct.iter_unpack('<q',raw)]
    assert len(vals)==math.comb(n+12,n)==row['count']
    assert min(vals)==row['wrong'] and vals.count(row['wrong'])==row['ties']
    assert sum(masses(row['witness'],[0]*n))==row['wrong']+19**n
    assert row['impossible']==(99*row['wrong']>19**n)

data = json.loads(Path('results/r479/minima.json').read_text())
q = json.loads(Path('results/r476/retry/V.json').read_text())['queries']
suffixes = list(it.combinations_with_replacement(patterns,3))
assert len(data)==len({(i,j) for i,j,*_ in data})==3072
for i,j,k,w,c in data:
    bits = format(i,'06b')
    xs = [q[bits[:z]] for z in range(6)]
    p,d = orders[j]
    extra = suffixes[k]
    ys = list(map(int,bits))+[int(tuple(x[a]*b for a,b in zip(p,d))>(0,0,0)) for x in extra]
    votes = masses(xs+list(extra),ys)
    assert votes[j]==c and sum(votes)==c+w
floor = min(Fraction(w,w+c) for i,j,k,w,c in data)
print(floor,float(floor),'impossible' if floor>Fraction(1,100) else 'possible')
