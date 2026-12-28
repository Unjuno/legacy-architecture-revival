"""Minimum possible posterior error over all comparison multisets."""
import itertools as it
import json
from math import comb
import os
from pathlib import Path
import sys
import numpy as np

os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
root = Path(sys.argv[1])
root.mkdir()
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
questions = list(it.product((-1,0,1),repeat=3))[:13]
target = ((0,1,2),(1,1,1))
orders.remove(target)
# Canonical target's first nonzero coordinate is negative on each pattern.
matches = np.array([[int(next(x[k]*d for k,d in zip(p,s) if x[k])<0)
                     for p,s in orders] for x in questions],dtype=np.uint8)
powers = np.array([19**i for i in range(12)],dtype=np.int64)
assert 48*19**11<2**63
for n in range(6,12):
    count = ties = 0
    best = 48*19**n
    iterator = it.combinations_with_replacement(range(13),n)
    with (root/f'{n}.i64').open('xb') as f:
        for batch in it.batched(iterator,8192):
            count += len(batch)
            agreement = matches[np.asarray(batch)].sum(axis=1,dtype=np.uint8)
            mass = powers[agreement].sum(axis=1)
            mass.astype('<i8').tofile(f)
            value = int(mass.min())
            if value<best:
                best = value
                ties = 0
                witness = batch[int(mass.argmin())]
            if value==best:
                ties += int((mass==best).sum())
    assert count==comb(12+n,n)
    row = dict(n=n,count=count,ties=ties,witness=[questions[i] for i in witness],
               wrong=best,correct=19**n,error=best/(best+19**n),
               impossible=99*best>19**n)
    print(row,flush=True)
    with (root/f'{n}.json').open('x') as f:
        print(json.dumps(row),file=f)
