"""Observation-aware canonical prefix search with matched final scoring."""
from r292 import clock, expit, encode, m
import numpy as np


def beam(trace,p):
    table = np.full((1,10),5,np.uint8)
    score = np.zeros(1)
    counts = []
    for j in range(10):
        seen = np.maximum(0,table[:,:j].max(1,initial=0))+1
        v = np.arange(5)
        need = max((j+1)//2+1 if j<9 else 5,5-(9-j))
        parent,child = np.where((v<=seen[:,None]) &
                                ((seen[:,None]>=need)|(v==seen[:,None])))
        table = table[parent]
        table[:,j] = child
        counts.append(len(table))
        if j==9:
            break
        score = score[parent]+np.log(np.maximum(p[5*j+child].astype(float),1e-7))
        if len(table)<=204:
            continue
        # Missing edges lead to sentinel 5. Ignore that bin in the lower bound.
        trans = np.pad(table,((0,0),(0,2)),constant_values=5)
        idx = np.arange(len(table))
        hits = np.zeros((2,len(table),6),np.int16)
        for q,y in trace:
            h = np.zeros(len(table),np.uint8)
            for ch in m.WORDS[q]:
                h = trans[idx,2*h+(ch=='b')]
            hits[y,idx,h] += 1
        lower = hits.min(0)[:,:5].sum(1)
        keep = np.lexsort((-score,lower))[:204]
        table,score = table[keep],score[keep]
    assert 0<len(table)<=1024
    pool = np.zeros((1024,11),np.uint8)
    pool[:,:10] = table[0]
    pool[:len(table),:10] = table
    return pool,counts


import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from scipy.special import expit
from r181 import draw, encode

from r228 import exclusions, five_targets, m, other, panel, scan

from r291 import select, clock


def propose(trace,key,weights,prior,guided):
    start = clock()
    if weights is None:
        p = prior
    else:
        w,v,b,c = weights
        p = expit(np.maximum(encode(trace)@w+b,0)@v+c)
    counts = []
    if guided:
        pool,counts = beam(trace,p)
    else:
        pool = draw(p,np.random.default_rng(key).random((1024,15)))
    sampled = clock()
    idx = np.arange(len(pool))
    delta = np.zeros((1024,5),np.int16)
    base = 0
    for q,y in trace:
        h = np.zeros(len(pool),np.uint8)
        for ch in m.WORDS[q]:
            h = pool[idx,2*h+(ch=='b')]
        delta[idx,h] += 1-2*y
        base += y
    scored = clock()
    masks = (np.arange(32,dtype=np.int16)[:,None]>>np.arange(5,dtype=np.int16))&1
    arms = {}
    for name in 'J':
        tick = clock()
        if name=='J':
            costs = base+delta@masks[1:31].T
            bits = costs.argmin(1)+1
            loss = costs[idx,bits-1]
        records = {}
        for n in (1024,):
            i = int(loss[:n].argmin())
            t = bytes(pool[i,:10])+bytes([bits[i]])
            assert max(t[:10])<5 and t[10]<32
            records[n] = dict(table=t.hex(),index=i,loss=int(loss[i]))
        arms[name] = dict(records=records,select_ns=clock()-tick)
    return pool,dict(expanded=counts,draw_ns=sampled-start,score_ns=scored-sampled,arms=arms)


def task(lib,key,gold,weights,prior):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    acquired = clock()
    data = {}
    for name in random.Random(key).sample('CELBA',5):
        if name=='C':
            tick = clock()
            ref = select('C',trace,scan(lib,trace),None)
            data[name] = dict(table=ref['table'],build_ns=clock()-tick)
        else:
            pool,r = propose(trace,key,weights if name in 'LA' else None,prior,name in 'BA')
            r['pool'] = pool.tobytes().hex()
            data[name] = r
    rng = random.Random(key+900000000)
    words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    target = bytes(m.accepts(*gold,x) for x in words)

    def evaluate(r):
        t = bytes.fromhex(r['table'])
        model = t[:10],t[10]
        r['exact'] = bool(m.equivalent(model,gold))
        r['correct'] = sum(m.accepts(*model,x)==y for x,y in zip(words,target))
        r['errors'] = sum(m.accepts(*model,m.WORDS[q])!=y for q,y in trace)
        assert r.get('loss',r['errors'])==r['errors']

    evaluate(data['C'])
    for name in 'ELBA':
        r = data[name]
        pool = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(-1,11)
        for mode,arm in r['arms'].items():
            for n,item in arm['records'].items():
                evaluate(item)
                match = (pool[:n,:10]==gold[0]).all(1)
                item['covered'] = bool(match.any())
                item['unique'] = len(set(map(bytes,pool[:n,:10])))
                assert not item['exact'] or item['covered']
    return dict(key=key,gold=gold,trace=trace,acquire_ns=acquired-start,data=data)


def main(root,search):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in ('r286/B/inputs','r291/tasks','r292/tasks'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    start = clock()
    with np.load('results/r181/train.npz') as f:
        prior = f['y'].mean(0)
    meta = dict(prior_ns=clock()-start,cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,
                numpy=np.__version__,revision=subprocess.getoutput('git rev-parse HEAD'),fits={})
    start = clock()
    lib = ct.CDLL(search)
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    assert lib.build223(1)==84723248
    meta['catalogue_ns'] = clock()-start
    with (root/'tasks.jsonl').open('x') as dst:
        for seed in range(29301,29304):
            start = clock()
            with np.load(f'results/r181/{seed-11200}.npz') as f:
                weights = tuple(f[f'arr_{j}'] for j in range(4))
            meta['fits'][seed] = clock()-start
            stream = five_targets(seed,seen)
            for i in range(128):
                print(json.dumps(task(lib,seed*1000+i,next(stream),weights,prior)),file=dst)
                assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
