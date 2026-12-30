"""Audit the full vote universe independently of lazy materialization."""
from itertools import product
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import run,equivalent

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
conflict = '--conflict' in sys.argv
start,count,arms = (33801,512,'DRTU') if conflict else (33701,384,'DRP')
seen = set()
if conflict:
    with open('results/r337/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
with open('results/r336/tasks.jsonl') as f:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
with (Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for i,row in enumerate(map(json.loads,f)):
        key = row['key']
        assert key==(start+i//count)*10000+i%count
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
        for a in arms:
            rec = row[a]
            trace = rec['trace']
            assert trace[:36]==row['D']['trace'][:36] and len(trace)==48
            order = list(range(511))
            random.Random(key+610000000).shuffle(order)
            rng = random.Random(key)
            loss = np.zeros(1024,int)
            used = np.zeros(511,int)
            first = {}
            intervention = None
            for j,(q,y) in enumerate(trace):
                value = run(gold,words[q])^int(rng.random()<.05)
                first.setdefault(q,value)
                assert y==(first[q] if a=='P' else value)
                if a in 'TU' and intervention is None and first[q]!=y:
                    intervention = j+1
                    assert trace[:j+1]==row['R']['trace'][:j+1]
                if j<36:
                    assert used[q]==0
                else:
                    if j==36:
                        assert np.array_equal(initial,loss)
                    best = loss.min()
                    assert rec['sizes'][j-36]==(initial<=best+1).sum()
                    margin = np.zeros(511,int)
                    for gap,weight in [(0,19),(1,1)]:
                        cols = np.flatnonzero(loss==best+gap)
                        margin += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
                    cap = 1 if a=='D' or j==intervention else 2
                    eligible = [v for v in order if used[v]<cap]
                    if j==intervention and a=='T':
                        eligible = [trace[j-1][0]]
                    assert q==min(eligible,key=lambda v:(abs(margin[v]),used[v]))
                used[q] += 1
                loss += votes[q]!=y
            raw = bytes(pool[loss.argmin(),1:])
            assert raw.hex()==rec['model'] and equivalent(raw,gold)==rec['exact']
            labels = bytes(run(raw,w) for w in test)
            assert labels.hex()==rec['labels']
            assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
assert i==3*count-1
print('Verified', (i+1)*len(arms), 'traces and products with 128 predictions each')
