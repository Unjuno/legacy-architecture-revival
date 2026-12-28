"""Independent dense bank replay without candidate pruning."""
from test_r368 import check
from test_r350 import votes
import gzip
import json
import math
import random
import sys
from pathlib import Path
import numpy as np


def verify(root):
    excluded = set()
    for n in (365,368,369):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as f:
            excluded.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    length = np.array([(q+1).bit_length()-1 for q in range(511)])
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for r in map(json.loads,f):
            assert tuple(r['gold'][0]) not in excluded
            bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
            assert list(map(bytes,bank))==sorted(set(map(bytes,bank)))
            v = votes(bank[:,1:])
            order = list(range(511))
            random.Random(r['key']+610000000).shuffle(order)
            weights = r['w']
            factor = np.array([round(1e6*math.tanh(w/2000)**2) for w in weights])[length]
            for a,batch in [('A',1),('B',4),('F',12)]:
                remaining = order.copy()
                cost = np.zeros(1024,int)
                loss = np.zeros(1024,int)
                for j,(q,y) in enumerate(r[a]['trace']):
                    if j==36:
                        assert np.array_equal(loss,bank[:,0])
                    if j>=36:
                        if (j-36)%batch==0:
                            mass = np.rint(1024*np.exp((cost.min()-cost)/1000)).astype(np.int64)
                            active = np.flatnonzero(mass)
                            yes = v[:,active]@mass[active]
                            score = yes*(mass.sum()-yes)*factor
                        assert q==max(remaining,key=score.__getitem__)
                    remaining.remove(q)
                    loss += v[q]!=y
                    cost += weights[length[q]]*(v[q]!=y)


if __name__=='__main__':
    root = Path(sys.argv[1])
    verify(root)
    check(root,sys.argv[2],371)
