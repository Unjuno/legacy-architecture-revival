"""Retrain the fixed R181 slot decoder with paired observation policies."""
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


def passive(key, prefix, gold):
    rng = random.Random(key)
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    for q,_ in prefix:
        order.remove(q)
        rng.random()
    out = prefix.copy()
    for q in order[:12]:
        word = m.WORDS[q]
        out.append([q,m.accepts(*gold,word)^int(rng.random()<RATES['H'][len(word)])])
    return out


def evaluate(row, nets, bank):
    key, gold = row['key'],row['gold']
    test = words(key,954000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    for a in random.Random(key).sample('PLCB',4):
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
    x = {a:[] for a in 'PLC'}
    y = []
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(35400,35404):
            stream = five_targets(seed,seen)
            train = seed==35400
            if not train:
                nets = {}
                for a in x:
                    tick = clock()
                    model = MLPClassifier((128,),max_iter=20,random_state=seed,
                        tol=0,n_iter_no_change=21).fit(np.array(x[a]),np.array(y,np.uint8))
                    nets[a] = (*model.coefs_,*model.intercepts_)
                    meta['fits'][a+str(seed)] = dict(ns=clock()-tick,loss=list(map(float,model.loss_curve_)))
                    np.savez(root/f'{a}{seed}.npz',*nets[a])
            for i in range(4096 if train else 256):
                key = seed*10000+i
                tick = clock()
                gold = next(stream)
                row = dict(key=key,gold=gold,target=clock()-tick)
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+354000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                src = trial(lib,key,gold,w,p,arms='LC')
                row.update(common=src['common'],C=src['C']['trace'],acq=src['C']['acquire'])
                if train:
                    row.update(L=src['L']['trace'],late=src['L']['acquire'])
                    tick = clock()
                    row['P'] = passive(key,row['C'][:36],gold)
                    row['passive_tail'] = clock()-tick
                    tick = clock()
                    t,b = gold
                    y.append([int(v==k) for v in t for k in range(5)]+[(b>>j)&1 for j in range(5)])
                    row['target'] += clock()-tick
                    for a in x:
                        tick = clock()
                        x[a].append(encode(row[a]))
                        row['encode'+a] = clock()-tick
                else:
                    row['pred'] = {}
                    evaluate(row,nets,src['C'])
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<600
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
