"""Audit the full vote universe independently of lazy materialization."""
from itertools import product
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from scipy.special import expit
from test_r310 import run,equivalent

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
confirm = '--confirm' in sys.argv
schedule = '--schedule' in sys.argv or confirm
delay = '--delay' in sys.argv or schedule
batch = '--batch' in sys.argv or delay
start = 34001 if batch else 33901
arms = 'LSBHQD' if batch else 'RLDH'
size = 2048 if delay else 256
if delay:
    start, arms = 34101, 'DQ'
seen = set()
if schedule:
    start, arms, size = 34201, 'DQTWU', 512
    with gzip.open('results/r341/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
if confirm:
    start, arms, size = 34301, 'DTW', 1024
    with gzip.open('results/r342/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
if delay:
    with open('results/r340/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
for seed in range(32701,32704):
    with np.load(f"results/r327_retry/{seed}.npz") as archive:
        seen.update(map(tuple,archive["edges"]))
if batch:
    with open('results/r339/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
with open('results/r338/tasks.jsonl') as f:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
root = Path(sys.argv[1])
with (gzip.open(root/'tasks.jsonl.gz','rt') if delay else (root/'tasks.jsonl').open()) as f:
    for i,row in enumerate(map(json.loads,f)):
        key = row['key']
        assert key==(start+i//size)*10000+i%size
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
        if not delay and i%size==0:
            with np.load(Path(sys.argv[1])/f'{33901+i//size}.npz') as model:
                w,v,bias,c = [model[f'arr_{k}'] for k in range(4)]
        prefix = row['D']['trace'][:36]
        x = np.zeros(511,np.float32)
        for q,y in prefix:
            x[q] = 1 if y else -1
        if not delay:
            margin = abs(expit(np.maximum(x@w+bias,0)@v+c)-.5)
        if confirm:
            assert row['T']['trace'][:47]==row['W']['trace'][:47]
        elif schedule:
            assert row['Q']['trace'][:47]==row['T']['trace'][:47]==row['W']['trace'][:47]
        for a in arms:
            rec = row[a]
            if delay and (i%size < 32 and a in ('DTW' if confirm else 'DT') if schedule else i%size < 64):
                timed = row[a+'5']
                assert len(timed['waits'])=={'Q':4,'T':5,'W':5,'D':13}[a]
                assert min(timed['waits'])>=5000000
                assert all(timed[k]==rec[k] for k in ('trace','model','labels','exact','correct'))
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
                if batch and j>=36 and a in 'SBHQTWU':
                    width = {'U':3,'Q':4}.get(a,12)
                    if (j in (36,40,44,47) if a in 'TW' else (j-36)%width==0):
                        gap = loss-loss.min()
                        weights = 19*(gap==0)+(gap==1)
                        if a=='T' and j==47 and sum(gap==0)>1:
                            weights = (gap==0).astype(int)
                        groups = [np.flatnonzero(weights)]
                        yes = votes@weights
                        single = yes*(weights.sum()-yes)
                    gain = np.zeros(511,int)
                    for cols in groups:
                        if len(cols)>1:
                            yes = votes[:,cols]@weights[cols]
                            gain += yes*(weights[cols].sum()-yes)
                    assert q==max(order,key=lambda k:(gain[k],single[k]))
                    if a!='S':
                        groups = [cols[votes[q,cols]==bit] for cols in groups
                                  if len(cols)>1 for bit in (0,1)]
                elif j>=36 and a in 'DH':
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
assert i+1==3*size
print('Verified',3*size*len(arms),'policies and products and',3*size*len(arms)*128,'predictions')
