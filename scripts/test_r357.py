"""Rebuild J with scalar enumeration, then independently score every prefix."""
import gzip
import json
from multiprocessing import Pool
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import audit, equivalent, run
from test_r355 import word
from test_r350 import votes


def score(tables,q,y,w):
    states = np.zeros((511,len(tables)),np.uint8)
    for depth in range(8):
        start = 2**depth-1
        end = 2*start+1
        for bit in range(2):
            states[end+bit:2*end+1:2] = tables[np.arange(len(tables)),2*states[start:end]+bit]
    answers = (tables[:,10]>>states[q])&1
    return (w[:,None]*(answers!=y[:,None])).sum(0)


def check(args):
    r,w,bank = args
    key = r['key']
    t,b = r['gold']
    gold = t+[b]
    trace = r['C']
    q,y = np.array(trace).T
    weights = np.array([w[len(word(k))] for k,z in trace])
    noise = random.Random(key)
    assert len(set(q))==len(q)==48
    for k,z in trace:
        x = word(k)
        assert z==run(gold,x)^int(noise.random()<(.09 if len(x)>6 else .01))
    tables = np.frombuffer(bytes.fromhex(bank),np.uint8).reshape(1024,12)
    errors = votes(tables[:,1:])[q]!=y[:,None]
    assert np.array_equal(errors[:36].sum(0),tables[:,0])
    base = bytes(tables[(weights@errors).argmin(),1:])
    rng = random.Random(key+957000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    truth = [run(gold,x) for x in test]
    p = r['pred']
    rec = dict(r['frontier'],**p['J'])
    starts = list(map(bytes.fromhex,rec['starts']))
    assert starts[0]==base[:10]
    cache = {}
    examples = [(list(map(int,bin(k+1)[3:])),z) for k,z in trace]
    audit(rec,starts,'W',examples,cache,gold,test,truth)
    j = bytes.fromhex(rec['model'])
    candidates = [v[1] for v in cache.values()]+[base]
    pool = np.frombuffer(b''.join(candidates),np.uint8).reshape(-1,11)
    costs = score(pool,q,y,weights)
    best = min(range(len(pool)-1),key=lambda i:(costs[i],candidates[i]!=j,candidates[i]))
    assert r['cost']==[costs[candidates.index(j)],costs[best],costs[-1]]
    winner = candidates[best]
    for a,model in [('B',base),('W',winner),('F',winner if costs[best]<costs[-1] else base)]:
        assert p[a]['model']==model.hex() and p[a]['exact']==equivalent(model,gold)
        labels = bytes(run(model,x) for x in test)
        assert labels.hex()==p[a]['labels'] and p[a]['correct']==sum(x==y for x,y in zip(labels,truth))
    return tuple(t)


def tasks(root):
    with gzip.open(root/'replay.gz','rt') as f,gzip.open('results/r356/tasks.jsonl.gz','rt') as g:
        for r,old in zip(map(json.loads,f),map(json.loads,g),strict=True):
            assert all(r[k]==old[k] for k in ('key','gold','C'))
            if 'fit' in old:
                w = old['fit']['weights']
            yield r,w,old['pool']
        assert r['key']==35603*10000+255
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            assert r['key']==(35701+i//256)*10000+i%256
            if i%16==0:
                w = r['fit']['weights']
            yield r,w,r['pool']


if __name__=='__main__':
    with Pool(3) as pool:
        graphs = list(pool.imap(check,tasks(Path(sys.argv[1]))))
    assert len(graphs)==len(set(graphs))==1536
    print('Verified 1536 searches and rerankings, 6144 products, 786432 labels')
