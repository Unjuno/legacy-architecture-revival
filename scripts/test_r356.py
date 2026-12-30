"""Independently replay calibrated ranking and every local move."""
import gzip
import json
from multiprocessing import Pool
from pathlib import Path
import random
import sys

import numpy as np
from test_r310 import audit, equivalent, run
from test_r353 import decode, votes
from test_r355 import word


def check(args):
    i,r,weights = args
    key = r['key']
    assert key==(35601+i//256)*10000+i%256
    t,b = r['gold']
    gold = t+[b]
    trace = r['C']
    pred = r['pred']
    bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
    v = votes(bank[:,1:])
    q,y = np.array(trace).T
    assert len(set(q))==len(q)==48
    noise = random.Random(key)
    for j,z in trace:
        w = word(j)
        assert 0<=j<511 and z==run(gold,w)^int(noise.random()<(.09 if len(w)>6 else .01))
    mismatch = v[q]!=y[:,None]
    assert np.array_equal(mismatch[:36].sum(0),bank[:,0])
    j = (np.array([weights[len(word(int(k)))] for k in q])@mismatch).argmin()
    base = bytes(bank[j,1:])
    assert pred['B']['model']==base.hex()
    assert pred['J']['starts'][0]==base[:10].hex()
    order = np.argsort(mismatch.sum(0),kind='stable')
    assert pred['K']['starts']==list(dict.fromkeys(bytes(bank[k,1:11]).hex() for k in order))[:4]
    for a in 'ST':
        assert pred[a]['starts'][0]==decode(trace,nets[i//256][a])[:10].hex()
    for a in 'STJ':
        assert pred[a]['starts'][1:]==pred['U']['starts'][1:]
    rng = random.Random(key+956000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    truth = [run(gold,w) for w in test]
    labels = bytes(run(base,w) for w in test)
    assert labels.hex()==pred['B']['labels'] and equivalent(base,gold)==pred['B']['exact']
    assert pred['B']['correct']==sum(x==y for x,y in zip(labels,truth))
    examples = [(list(map(int,bin(j+1)[3:])),z) for j,z in trace]
    cache = {}
    for a in 'USTJK':
        rec = pred[a]
        audit(rec,list(map(bytes.fromhex,rec['starts'])),'W',examples,cache,gold,test,truth)
    return tuple(t)


nets = []
for seed in range(35501,35504):
    block = {}
    for a in 'ST':
        with np.load(f'results/r355/{a}{seed}.npz') as f:
            block[a] = tuple(f.values())
    nets.append(block)


def tasks(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            if i%16==0:
                weights = r['fit']['weights']
            yield i,r,weights


if __name__=='__main__':
    prior = set()
    for n in [354,355]:
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as f:
            prior.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    with Pool(3) as pool:
        graphs = list(pool.imap(check,tasks(Path(sys.argv[1]))))
    assert len(graphs)==len(set(graphs))==768 and prior.isdisjoint(graphs)
    print('Verified 768 bank winners, 3840 searches, 4608 products and 589824 labels')
