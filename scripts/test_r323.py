"""Independent score, query, credit and product audit for each prefix."""
import itertools
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import equivalent,run

words = [''.join(x) for n in range(9) for x in itertools.product('ab',repeat=n)]


def check(r,trace,key,gold,credit,test,truth):
    pool = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)
    n = len(pool)
    assert n==r['size'] and 1<=n<=1024
    assert r['covered']==bool((pool[:,1:]==gold).all(1).any())
    assert not r['covered'] or r['shortlisted']
    h = np.zeros((511,n),np.uint8)
    idx = np.arange(n)
    for depth in range(8):
        lo = (1<<depth)-1
        hi = 2*lo+1
        for bit in range(2):
            h[hi+bit:2*hi+1:2] = pool[idx,1+2*h[lo:hi]+bit]
    votes = (pool[:,11]>>h)&1
    qs,ys = np.array(trace).T
    loss = (votes[qs]!=ys[:,None]).sum(0)
    assert np.array_equal(loss,pool[:,0]) and loss.max()<=loss.min()+1
    available = sorted(set(range(511))-set(qs))
    random.Random(key+610000000).shuffle(available)
    noise = random.Random(key+620000000)
    stop = len(r['steps'])
    assert stop<=8
    for j,(q,y) in enumerate(r['steps']):
        assert (loss<=loss.min()+8-j).sum()>1
        margin = np.zeros(511,int)
        for gap,weight in [(0,19),(1,1)]:
            cols = np.flatnonzero(loss==loss.min()+gap)
            margin += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
        assert q==available.pop(abs(margin[available]).argmin())
        assert y==run(gold,words[q])^int(noise.random()<.05)
        loss += votes[q]!=y
    assert stop==8 or (loss<=loss.min()+8-stop).sum()==1
    finalists = np.flatnonzero(loss==loss.min())
    assert (len(finalists)>1)==r['tied']
    credit += 8-stop
    k = finalists[0]
    if credit>0 and r['tied']:
        q,y = r['extra']
        order = list(range(511))
        random.Random(key+320000000).shuffle(order)
        counts = votes[:,finalists].sum(1,dtype=int)
        assert q==max(order,key=lambda x:min(counts[x],len(finalists)-counts[x]))
        assert y==run(gold,words[q])^int(noise.random()<.05)
        k = min(finalists,key=lambda j:votes[q,j]!=y)
        credit -= 1
    else:
        assert not r['extra']
    assert credit==r['credit']>=0
    model = bytes(pool[k,1:])
    assert model.hex()==r['model'] and equivalent(model,gold)==r['exact']
    labels = bytes(run(model,w) for w in test)
    assert labels.hex()==r['labels'] and sum(x==y for x,y in zip(labels,truth))==r['correct']
    return credit


with open('results/r322/tasks.jsonl') as f,(Path(sys.argv[1])/'tasks.jsonl').open() as g:
    for i,(old,row) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
        if i%1024==0:
            credit = dict.fromkeys([32,36,40],0)
        key = row['key']
        assert key==old['key']==(32201+i//1024)*10000+i%1024
        t,b = old['gold']
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        for n in credit:
            credit[n] = check(row[str(n)],old['trace'][:n],key,gold,credit[n],test,truth)
assert i==3071
print('Verified 9216 banks, stop conditions, credits and products, 1179648 predictions')
