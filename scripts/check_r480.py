"""Independent reduction from canonical R478 spectra and small dense recursion."""
from functools import lru_cache
import gzip
import itertools as it
from math import comb
from pathlib import Path
import sys
import numpy as np
from r480 import patterns, solve

root = Path(sys.argv[1])
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
votes = np.array([[int(next(x[j]*s for j,s in zip(p,d) if x[j])>0)
                   for p,d in orders] for x in patterns])
with gzip.open(root/'leaves.gz','rt') as f:
    rows = np.array([list(map(int,line.split())) for line in f])
assert int((root/'count.txt').read_text())==comb(34,9)
assert len(set(map(tuple,rows[:,:9])))==len(rows)
mass = 19**votes[rows[:,:9]].sum(axis=1)
assert np.array_equal(mass.argmax(axis=1),rows[:,9])
assert np.array_equal(mass.max(axis=1),rows[:,10])
assert np.array_equal(mass.sum(axis=1),rows[:,10]+rows[:,11])
assert (2*rows[:,10]>99*rows[:,11]).all()
# At most one mismatch. Removing a mismatch can only improve precision.
expected = 0
for n in (7,8,9):
    w = np.frombuffer(gzip.open(f'results/r478/{n}.i64.gz').read(),'<i8')
    eligible = 99*w < 2*19**n
    if n==7:
        assert not eligible.any()
    if n==9:
        expected += int(eligible.sum())
    if n==8:
        for good,seq in zip(eligible,it.combinations_with_replacement(range(25,12,-1),8),strict=True):
            if good:
                for x in range(13):
                    weights = 19**votes[list(seq)+[x]].sum(axis=0)
                    expected += int(2*19**8>99*(int(weights.sum())-19**8))
assert len(rows)==48*expected

# Compare with dense recursion for two targets at depth three.
@lru_cache(None)
def dense(a,b,n):
    if not n:
        return max(0,2*max(a,b)-99*min(a,b))
    return max(sum(dense(a*(19 if x==y else 1),b*(19 if z==y else 1),n-1)
                   for y in (0,1)) for x,z in votes[:13,:2].tolist())


leaves = {}
for s in it.combinations_with_replacement(range(26),3):
    a,b = map(int,19**votes[list(s),:2].sum(axis=0))
    if 2*max(a,b)>99*min(a,b):
        leaves[bytes(s)] = (int(b>a),max(a,b),min(a,b))
assert solve(leaves,3,1)['value']==dense(1,1,3)>0
print(len(rows),expected,dense(1,1,3))
