"""Exact optimized suffix for every fixed prefix and proposed order."""
import itertools as it
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
root.mkdir()
questions = json.loads(Path('results/r476/retry/V.json').read_text())['queries']
orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
patterns = list(it.product((-1,0,1),repeat=3))[:13]
suffixes = list(it.combinations_with_replacement(range(13),3))


def votes(x):
    return np.array([int(tuple(x[k]*s for k,s in zip(p,d))>(0,0,0)) for p,d in orders])


prefix = []
for j in range(64):
    b = format(j,'06b')
    prefix.append(19**sum(votes(questions[b[:i]])==int(b[i]) for i in range(6)))
prefix = np.array(prefix,dtype=np.int64)
v = np.array(list(map(votes,patterns)))[np.array(suffixes)]
rows = []
for k in range(48):
    factors = 19**(v==v[:,:,k:k+1]).sum(axis=1)
    total = prefix@factors.T
    for j,z in enumerate(total):
        correct = int(prefix[j,k])*19**3
        rows.append([j,k,int(z.argmin()),int(z.min())-correct,correct])
with (root/'minima.json').open('x') as f:
    print(json.dumps(rows),file=f)
