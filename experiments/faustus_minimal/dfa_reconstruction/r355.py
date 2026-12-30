"""R355: optimization budget on frozen R354 C data."""
from pathlib import Path
import ctypes as ct
import gzip
import json
import os
import random
import sys
import time

import numpy as np
from r181 import encode, MLPClassifier
from r326 import construct
from r350 import excluded, Answer, clock, five_targets, m, RATES, setup, trial, words
from r352 import calibrate


def evaluate(row, nets, bank):
    key, gold = row['key'],row['gold']
    test = words(key,955000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    for a in random.Random(key).sample('STB',3):
        tick = clock()
        if a=='B':
            raw = bytes.fromhex(bank['model'])
        else:
            raw = construct(None,'D',key,row['C'],None,nets[a])[0]
        assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
        model = raw[:10],raw[10]
        start = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        end = clock()
        row['pred'][a] = dict(model=raw.hex(),labels=labels.hex(),
            correct=sum(x==y for x,y in zip(labels,truth)),
            exact=bool(m.equivalent(model,gold)),edges=tuple(raw[:10])==gold[0],
            build=start-tick+(bank['select'] if a=='B' else 0),execute=end-start)


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = excluded(True)
    with open('results/r340/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open('results/r341/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads, f))
    with gzip.open("results/r342/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r343/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r346/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r347/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r348/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r349/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r350/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["gold"][0]) for r in map(json.loads, f))
    with gzip.open("results/r351/tasks.jsonl.gz","rt") as f:
        seen.update(tuple(r["H"]["gold"][0]) for r in map(json.loads, f))
    with open('results/r353/tasks.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta,lib = setup(so,cpu,True)
    lib.acquire350.argtypes = [ct.c_void_p,ct.c_void_p,Answer,ct.c_void_p]
    lib.select348.argtypes = [ct.c_void_p]*4
    meta.update(excluded=len(seen),fits={},sklearn=m.sklearn.__version__)

    with gzip.open('results/r354/tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==4864
    seen.update(tuple(r['gold'][0]) for r in rows)
    meta['excluded'] = len(seen)
    train = rows[:4096]
    x = np.array([encode(r['C']) for r in train])
    y = np.array([[int(v==k) for v in t for k in range(5)]+
                  [(b>>j)&1 for j in range(5)] for t,b in
                  (r['gold'] for r in train)],np.uint8)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(35501,35504):
            stream = five_targets(seed,seen)
            nets = {}
            for a,n in [('S',20),('T',200)]:
                tick = clock()
                model = MLPClassifier((128,),max_iter=n,random_state=seed-100,
                    tol=0,n_iter_no_change=201).fit(x,y)
                elapsed = clock()-tick
                nets[a] = (*model.coefs_,*model.intercepts_)
                name = a+str(seed)
                meta['fits'][name] = dict(ns=elapsed,loss=list(map(float,model.loss_curve_)))
                np.savez(root/f'{name}.npz',*nets[a])
                raw = [construct(None,'D',r['key'],r['C'],None,nets[a])[0] for r in train]
                (root/f'{name}.bin').write_bytes(b''.join(raw))
            assert meta['fits']['S'+str(seed)]['loss']==meta['fits']['T'+str(seed)]['loss'][:20]
            for i in range(256):
                key = seed*10000+i
                gold = next(stream)
                row = dict(key=key,gold=gold,pred={})
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+355000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                src = trial(lib,key,gold,w,p,arms='LC')
                row.update(common=src['common'],C=src['C']['trace'],acq=src['C']['acquire'])
                evaluate(row,nets,src['C'])
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
