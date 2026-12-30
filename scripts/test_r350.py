"""Verify all proposals with exhaustive vote arrays and unclipped full-bank rescoring."""
import math
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import run,equivalent


def votes(tables):
    assert tables.shape==(1024,11)
    assert tables[:,:10].max()<5 and tables[:,10].max()<31 and tables[:,10].min()>0
    states = np.zeros((511,1024),np.uint8)
    for depth in range(8):
        lo = 2**depth-1
        hi = 2*lo+1
        for bit in range(2):
            states[hi+bit:2*hi+1:2] = tables[np.arange(1024),2*states[lo:hi]+bit]
    return (tables[:,10]>>states)&1


def verify(r,weights,arms,rates):
    length = np.array([(q+1).bit_length()-1 for q in range(511)])
    key = r['key']
    t,b = r['gold']
    gold = t+[b]
    rng = random.Random(key+900000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    truth = [run(gold,w) for w in test]
    pool = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
    base = votes(pool[:,1:])
    assert (np.diff(pool[:,0].astype(int))>=0).all()
    for a in arms:
        rec = r[a]
        assert rec['trace'][:36]==r['L']['trace'][:36] and len(rec['trace'])==48
        order = list(range(511))
        random.Random(key+610000000).shuffle(order)
        if a=='S':
            order.sort(key=length.__getitem__)
        factor = np.ones(511,dtype=np.int64)
        if a in 'CMP':
            p = [1/(1+math.exp(w/1000)) for w in weights[a]]
            factor = np.array([round(1e6*(1-2*x)**2) for x in p],np.int64)[length]
        noise = random.Random(key)
        loss = np.zeros(1024,int)
        cost = np.zeros(1024,int)
        for j,(q,y) in enumerate(rec['trace']):
            word = bin(q+1)[3:].translate(str.maketrans('01','ab'))
            assert y==run(gold,word)^int(noise.random()<rates[len(word)])
            if j==36:
                assert np.array_equal(pool[:,0],loss)
            if j>=36:
                gap = loss-loss.min()
                cols = np.flatnonzero(gap<=1)
                w = np.where(gap[cols]==0,19,1)
                yes = base[:,cols]@w
                score = yes*(w.sum()-yes)*factor
                assert q==order[score[order].argmax()]
            order.remove(q)
            loss += base[q]!=y
            cost += weights['C'][len(word)]*(base[q]!=y)
        model = bytes(pool[cost.argmin(),1:])
        assert model.hex()==rec['model'] and equivalent(model,gold)==rec['exact']
        pred = bytes(run(model,w) for w in test)
        assert pred.hex()==rec['labels'] and rec['correct']==sum(x==y for x,y in zip(pred,truth))


if __name__=='__main__':
    root = Path(sys.argv[1])
    meta = json.loads((root/'meta.json').read_text())
    seen = set()
    with gzip.open('results/r349/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            key = r['key']
            assert key==(35001+i//512)*10000+i%512
            t,b = r['gold']
            assert tuple(t) not in seen
            seen.add(tuple(t))
            gold = t+[b]
            weights = meta['fits'][i//512]['weights']
            verify(r,weights,'LSCM',[.01]*7+[.09]*2)
    assert i==1535
    print('Verified 6144 policies, weighted winners and products, 786432 labels')
