"""Joint error penalties on R480's exact positive support."""
from fractions import Fraction
import gzip
import itertools as it
import json
from pathlib import Path
import sys
from r480 import solve,patterns

root = Path(sys.argv[1])
root.mkdir()
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
votes = [[int(next(x[k]*s for k,s in zip(p,d) if x[k])>0) for p,d in orders] for x in patterns]
support = {}
with gzip.open('results/r480/leaves.gz','rt') as f:
    for line in f:
        *indices,a,c,e = map(int,line.split())
        agree = list(map(sum,zip(*(votes[i] for i in indices))))
        assert c==19**agree[a]
        assert e==sum(19**m for m in agree)-c
        pair_error = sum(135 if m==9 else int(m in (7,8)) for i,m in enumerate(agree) if i!=a)
        support[bytes(indices)] = (a,c,e,pair_error)
assert len(support)==53136
for price in (1,2,3,4,5,6,8):
    leaves = {s:(a,c*3600,e*3600+price*20**9*w) for s,(a,c,e,w) in support.items()}
    policy = solve(leaves,9,1)
    upper = Fraction(policy['value'],48*20**9*3600)+Fraction(price,20)
    policy['upper'] = str(upper)
    print(price,float(upper),flush=True)
    with (root/f'p{price}.json').open('x') as f:
        print(json.dumps(policy),file=f)
