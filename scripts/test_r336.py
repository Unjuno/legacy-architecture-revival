"""Audit the full vote universe independently of lazy materialization."""
from itertools import product
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import run,equivalent

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
seen = set()
with open('results/r334/tasks.jsonl') as f:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
with (Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for i,row in enumerate(map(json.loads,f)):
        key = row['key']
        assert key==(33601+i//256)*10000+i%256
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
        n = row['n']
        assert n==(initial<=initial.min()+1).sum()
        assert row['N']['trace']==row['L']['trace']
        assert row['E']['trace']==row['D']['trace']
        for a,limit in [('N',n),('E',1024)]:
            trace = row[a]['trace']
            assert trace[:36]==row['N']['trace'][:36] and len(trace)==48
            order = list(range(511))
            random.Random(key+610000000).shuffle(order)
            rng = random.Random(key)
            loss = np.zeros(1024,int)
            for j,(q,y) in enumerate(trace):
                assert y==run(gold,words[q])^int(rng.random()<.05)
                if j>=36:
                    if j==36:
                        assert np.array_equal(initial,loss)
                    best = loss[:limit].min()
                    if a=='E':
                        assert row['sizes'][j-36]==(initial<=best+1).sum()
                    margin = np.zeros(511,int)
                    for gap,weight in [(0,19),(1,1)]:
                        cols = np.flatnonzero(loss[:limit]==best+gap)
                        margin += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
                    assert q==order[abs(margin[order]).argmin()]
                order.remove(q)
                loss += votes[q]!=y
            for arm in ('NL' if a=='N' else 'ED'):
                rec = row[arm]
                raw = bytes(pool[loss[:n if arm=='N' else 1024].argmin(),1:])
                assert raw.hex()==rec['model'] and equivalent(raw,gold)==rec['exact']
                labels = bytes(run(raw,w) for w in test)
                assert labels.hex()==rec['labels']
                assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
assert i==767
print('Verified 9216 admission counts, 3072 traces and products, 393216 predictions')
