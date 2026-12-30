"""Recompute the full vote arrays, all four rankings and product checks."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import equivalent,run


def votes(bank):
    h = np.zeros((511,1024),np.uint8)
    for depth in range(8):
        lo = 2**depth-1
        hi = 2*lo+1
        for bit in range(2):
            h[hi+bit:2*hi+1:2] = bank[np.arange(1024),1+2*h[lo:hi]+bit]
    return (bank[:,11]>>h)&1


seen = set()
with gzip.open('results/r343/tasks.jsonl.gz','rt') as src:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
with gzip.open(Path(sys.argv[1])/'tasks.jsonl.gz','rt') as src:
    for i,r in enumerate(map(json.loads,src)):
        key = r['key']
        assert key==(34601+i//512)*10000+i%512
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        assert len(r['F'])==len(r['R'])==48 and r['F'][:40]==r['R'][:40]
        banks = {a:np.frombuffer(bytes.fromhex(r['banks'][a]),np.uint8).reshape(1024,12) for a in 'FR'}
        v = {a:votes(banks[a]) for a in 'FR'}
        for a in 'FR':
            rng = random.Random(key)
            order = list(range(511))
            random.Random(key+610000000).shuffle(order)
            loss = {k:np.zeros(1024,int) for k in 'FR'}
            for j,(q,y) in enumerate(r[a]):
                assert y==run(gold,bin(q+1)[3:].translate(str.maketrans('01','ab')))^int(rng.random()<.05)
                if j>=36:
                    k = 'F' if j<40 else a
                    gap = loss[k]-loss[k].min()
                    cols = np.flatnonzero(gap<=1)
                    w = np.where(gap[cols]==0,19,1)
                    margin = abs(2*(v[k][:,cols]@w)-w.sum())
                    assert q==order[margin[order].argmin()]
                order.remove(q)
                for k in 'FR':
                    loss[k] += v[k][q]!=y
                    if j+1==dict(F=36,R=40)[k]:
                        assert np.array_equal(loss[k],banks[k][:,0])
            for k in 'FR':
                rec = r[a+k]
                raw = bytes(banks[k][loss[k].argmin(),1:])
                assert raw.hex()==rec['model'] and equivalent(raw,gold)==rec['exact']
                pred = bytes(run(raw,w) for w in test)
                assert pred.hex()==rec['labels']
                assert rec['correct']==sum(x==y for x,y in zip(pred,truth))
assert i==1535
print('Verified 3072 traces, 6144 winners and products, 786432 labels')
