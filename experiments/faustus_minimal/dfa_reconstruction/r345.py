"""Compare full re-indexing and local table proposals on identical noisy answers."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time

import numpy as np
from r245 import rerank
from r310 import equivalents, search, draw
from r326 import construct
from r339 import setup, task, clock, words, m


def loss(t,trace):
    return sum(m.accepts(t[:10],t[10],m.WORDS[q])!=y for q,y in trace)


def propose(lib,key,a,trace,bank,base,weights):
    if a=='B':
        return base,{},[]
    if a in 'RX':
        x = np.array(trace,np.int32)
        pool = np.empty_like(bank)
        stats = np.zeros(6,np.int32)
        assert lib.reopen345(x.ctypes.data,pool.ctypes.data,stats.ctypes.data)==1024
        winner = bytes(pool[0,1:])
        if a=='R' and pool[0,0]>=loss(base,trace):
            winner = base
        return winner,dict(minimum=int(pool[0,0])),pool
    if a=='A':
        t,_ = construct(None,'D',key,trace,None,weights)
        return t,{},[]
    if a=='K':
        ids,_ = rerank(bank,trace[36:])
        starts = list(dict.fromkeys(bytes(bank[j,1:11]) for j in ids))[:4]
        assert len(starts)==4
    else:
        u = np.random.default_rng(key+313000000).random((4,15))
        starts = [bytes(x[:10]) for x in draw(np.ones(55),u)]
        if a=='G':
            starts[0] = construct(None,'D',key,trace,None,weights)[0][:10]
    rec,models = search(starts,'W',trace)
    rec['starts'] = [x.hex() for x in starts]
    return bytes.fromhex(rec.pop('model')),rec,models


def evaluate(lib,r,weights,primary):
    key,gold = r['key'],r['gold']
    bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
    target = bytes(gold[0]+[gold[1]])
    present = bool((bank[:,1:]==list(target)).all(1).any())
    if present and not primary:
        return
    src = task(lib,key,gold,None,True,policies='D')
    d = src['D']
    assert r['pool']==src['pool'] and d['trace']==r['D']['trace'] and d['model']==r['D']['model']
    base = bytes.fromhex(d['model'])
    row = dict(key=key,primary=primary,present=present,supply=src['common']+d['rank']+d['select'])
    test = words(key,945000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    variants = equivalents(*gold)
    for a in random.Random(key+345).sample('BRXAGUK',7):
        tick = clock()
        t,rec,models = propose(lib,key,a,d['trace'],bank,base,weights)
        assert len(t)==11 and max(t[:10])<5 and t[10]<32
        built = clock()
        labels = bytes(m.accepts(t[:10],t[10],w) for w in test)
        end = clock()
        if a in 'RX':
            rec['covered'] = bool((models[:,1:]==list(target)).all(1).any())
        elif a in 'GUK':
            rec['covered'] = not variants.isdisjoint(models)
        rec.update(model=t.hex(),labels=labels.hex(),build=built-tick,execute=end-built,
                   correct=sum(x==y for x,y in zip(labels,truth)),exact=bool(m.equivalent((t[:10],t[10]),gold)),
                   errors=loss(t,d['trace']))
        row[a] = rec
    return row


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta,lib = setup(so,cpu,True)
    lib.reopen345.argtypes = [ct.c_void_p]*3
    meta['load'] = []
    with gzip.open('results/r343/tasks.jsonl.gz','rt') as src,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,src)):
            if i%1024==0:
                tick = clock()
                with np.load(f'results/r181/{18101+i//1024}.npz') as f:
                    weights = tuple(f[f'arr_{j}'] for j in range(4))
                meta['load'].append(clock()-tick)
            row = evaluate(lib,r,weights,i%1024<256)
            if row:
                print(json.dumps(row),file=dst)
            assert time.process_time()<360
    assert i==3071
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
