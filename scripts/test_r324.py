"""Independent bank scores, query choices and product audit."""
import itertools
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import equivalent,run

words = [''.join(x) for n in range(9) for x in itertools.product('ab',repeat=n)]


def check(r,a,key,gold,test,truth):
    pool = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)
    n = len(pool)
    assert n==r['size'] and 1<=n<=1024
    assert r['covered']==bool((pool[:,1:]==gold).all(1).any())
    h = np.zeros((511,n),np.uint8)
    idx = np.arange(n)
    for depth in range(8):
        lo = (1<<depth)-1
        hi = 2*lo+1
        for bit in range(2):
            h[hi+bit:2*hi+1:2] = pool[idx,1+2*h[lo:hi]+bit]
    votes = (pool[:,11]>>h)&1
    trace = r["trace"][:40 if a=="B" else 36]
    qs,ys = np.array(trace).T
    loss = (votes[qs]!=ys[:,None]).sum(0)
    assert np.array_equal(loss,pool[:,0]) and loss.max()<=loss.min()+1
    available = list(range(511))
    random.Random(key+610000000).shuffle(available)
    rng = random.Random(key)
    assert len(r['trace'])==48
    for j,(q,y) in enumerate(r['trace']):
        assert y==run(gold,words[q])^int(rng.random()<.05)
        if j >= (36 if a=='A' else 40):
            margin = np.zeros(511,int)
            for gap,weight in [(0,19),(1,1)]:
                cols = np.flatnonzero(loss==loss.min()+gap)
                margin += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
            assert q==available[abs(margin[available]).argmin()]
        available.remove(q)
        if j>=len(trace):
            loss += votes[q]!=y
    model = bytes(pool[loss.argmin(),1:])
    assert model.hex()==r['model'] and equivalent(model,gold)==r['exact']
    labels = bytes(run(model,w) for w in test)
    assert labels.hex()==r['labels'] and sum(x==y for x,y in zip(labels,truth))==r['correct']


seen = set()
with (Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for i,row in enumerate(map(json.loads,f)):
        key = row['key']
        assert key==(32401+i//512)*10000+i%512
        t,b = row['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        assert row['A']['bank']==row['R']['bank']
        assert row['B']['trace'][:40]==row['R']['trace'][:40]
        assert row['A']['trace'][:36]==row['R']['trace'][:36]
        for a in 'ARB':
            check(row[a],a,key,gold,test,truth)
assert i==1535
print('Verified 4608 banks, query traces, products and 589824 predictions')
