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


def verify(root,cycle=371):
    excluded = set()
    for n in [365,368,369,*range(371,min(cycle,375)),*range(376,cycle)]:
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
            extra = {371:[('B',4)],372:[('D',12)],373:[('G',12)],
                     374:[('B',6),('G',12),('R',12),('M',6)]}
            if cycle==374:
                assert r['F']['trace'][:42]==r['B']['trace'][:42]
                assert r['G']['trace'][:42]==r['M']['trace'][:42]==r['R']['trace'][:42]
            if cycle in (378,379):
                policies = [('M',6)]
            elif cycle in (376,377):
                policies = [('A',1),('M',6)] if cycle==376 else [('B',6),('M',6)]
            else:
                policies = [('A',1),*extra[cycle],('F',12)]
            for a,batch in policies:
                used = set()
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
                            if a=='D':
                                parts = np.packbits(v[:,active]^v[:,active[:1]],axis=1)
                                codes = list(map(bytes,parts))
                                used.add(bytes(parts.shape[1]))
                            if a in 'GRM':
                                signatures = np.zeros(len(active),int)
                                base = score
                        if a in 'GRM':
                            if a=='R' and j==42:
                                signatures.fill(0)
                            # Rebuild equivalence classes from binary prediction histories.
                            score = np.zeros(511,np.int64)
                            for tag in np.unique(signatures):
                                ids = active[signatures==tag]
                                if len(ids)>1:
                                    yes = v[:,ids]@mass[ids]
                                    score += yes*(mass[ids].sum()-yes)*factor
                            if not score[remaining].any():
                                score = base
                            signatures = 2*signatures+v[q,active]
                        options = remaining
                        if a=='D':
                            options = [k for k in remaining if codes[k] not in used] or remaining
                            used.add(codes[q])
                        assert q==max(options,key=score.__getitem__)
                    remaining.remove(q)
                    loss += v[q]!=y
                    cost += weights[length[q]]*(v[q]!=y)


if __name__=='__main__':
    root = Path(sys.argv[1])
    verify(root)
    check(root,sys.argv[2],371)
