"""Recreate calibration tables, all votes, weighted winners and products."""
import gzip
import json
import math
from pathlib import Path
import random
import sys

import numpy as np
from test_r310 import run,equivalent


def weight(p):
    p = min(.4,max(.002,p))
    return round(1000*math.log((1-p)/p))


def check_fit(c,j):
    seed = 34811+j
    rates = [.05]*9 if c=='U' else [.01]*7+[.09]*2
    info = meta['fits'][j][c]
    with np.load(root/f'{seed}{c}.npz') as f:
        flips = np.random.default_rng(seed).random((512,9))<rates
        assert np.array_equal(f['flips'],flips)
        assert info['counts']==flips.sum(0).tolist() and info['epochs']==40
        w,v,b,d = [f[f'arr_{k}'] for k in range(4)]
        logits = np.maximum(0,w+b)@v+d
    weights = dict(B=[1]*9,C=[weight((n+1)/514) for n in info['counts']],
                   M=[weight(1/(1+math.exp(-x))) for x in logits[:,0]],O=list(map(weight,rates)))
    assert weights==info['weights']
    return rates,weights


root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
seen = set()
with gzip.open('results/r347/tasks.jsonl.gz','rt') as src:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,r in enumerate(map(json.loads,f)):
        if i%512==0:
            fits = {c:check_fit(c,i//512) for c in 'UH'}
        key = r['key']
        assert key==(34801+i//512)*10000+i%512
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        for c in 'UH':
            rates,weights = fits[c]
            row = r[c]
            bank = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12)
            h = np.zeros((511,1024),np.uint8)
            for depth in range(8):
                lo = 2**depth-1
                hi = 2*lo+1
                for bit in range(2):
                    h[hi+bit:2*hi+1:2] = bank[np.arange(1024),1+2*h[lo:hi]+bit]
            votes = (bank[:,11]>>h)&1
            order = list(range(511))
            random.Random(key+610000000).shuffle(order)
            noise = random.Random(key)
            scores = {a:np.zeros(1024,int) for a in weights}
            assert len(row['trace'])==48
            for j,(q,y) in enumerate(row['trace']):
                word = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                assert y==run(gold,word)^int(noise.random()<rates[len(word)])
                if j==36:
                    assert np.array_equal(scores['B'],bank[:,0])
                if j>=36:
                    gap = scores['B']-scores['B'].min()
                    cols = np.flatnonzero(gap<=1)
                    w = np.where(gap[cols]==0,19,1)
                    margin = abs(2*(votes[:,cols]@w)-w.sum())
                    assert q==order[margin[order].argmin()]
                order.remove(q)
                for a,table in weights.items():
                    scores[a] += table[len(word)]*(votes[q]!=y)
            for a in 'DBCMO':
                rec = row[a]
                model = bytes(bank[scores['B' if a=='D' else a].argmin(),1:])
                assert model.hex()==rec['model'] and equivalent(model,gold)==rec['exact']
                labels = bytes(run(model,w) for w in test)
                assert labels.hex()==rec['labels']
                assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
assert i==1535
print('Verified 6 fits, 3072 policies, 15360 products and 1966080 labels')
