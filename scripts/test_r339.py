"""Audit the full vote universe independently of lazy materialization."""
from itertools import product
import json
from pathlib import Path
import random
import sys
import numpy as np
from scipy.special import expit
from test_r310 import run,equivalent

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
seen = set()
for seed in range(32701,32704):
    with np.load(f"results/r327_retry/{seed}.npz") as archive:
        seen.update(map(tuple,archive["edges"]))
with open('results/r338/tasks.jsonl') as f:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
with (Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for i,row in enumerate(map(json.loads,f)):
        key = row['key']
        assert key==(33901+i//256)*10000+i%256
        t,b = row['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        pool = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12)
        h = np.zeros((511,1024),np.uint8)
        idx = np.arange(1024)
        for depth in range(8):
            lo = 2**depth-1
            hi = 2*lo+1
            for bit in range(2):
                h[hi+bit:2*hi+1:2] = pool[idx,1+2*h[lo:hi]+bit]
        votes = (pool[:,11]>>h)&1
        initial = pool[:,0].astype(int)
        assert (np.diff(initial)>=0).all()
        if i%256==0:
            with np.load(Path(sys.argv[1])/f'{33901+i//256}.npz') as model:
                w,v,bias,c = [model[f'arr_{k}'] for k in range(4)]
        prefix = row['D']['trace'][:36]
        x = np.zeros(511,np.float32)
        for q,y in prefix:
            x[q] = 1 if y else -1
        margin = abs(expit(np.maximum(x@w+bias,0)@v+c)-.5)
        for a in 'RLDH':
            rec = row[a]
            trace = rec['trace']
            assert trace[:36]==prefix and len(trace)==48
            order = list(range(511))
            random.Random(key+610000000).shuffle(order)
            if a in 'LH':
                order.sort(key=margin.__getitem__)
            rng = random.Random(key)
            loss = np.zeros(1024,int)
            for j,(q,y) in enumerate(trace):
                assert y==run(gold,words[q])^int(rng.random()<.05)
                if j==36:
                    assert np.array_equal(initial,loss)
                if j>=36 and a in 'DH':
                    gap = loss-loss.min()
                    balance = np.zeros(511,int)
                    for d,weight in [(0,19),(1,1)]:
                        cols = np.flatnonzero(gap==d)
                        balance += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
                    assert q==order[abs(balance[order]).argmin()]
                elif j>=36:
                    assert q==order[0]
                order.remove(q)
                loss += votes[q]!=y
            raw = bytes(pool[loss.argmin(),1:])
            assert raw.hex()==rec['model'] and equivalent(raw,gold)==rec['exact']
            labels = bytes(run(raw,w) for w in test)
            assert labels.hex()==rec['labels']
            assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
assert i==767
print('Verified 3072 policies and products, 393216 predictions')
