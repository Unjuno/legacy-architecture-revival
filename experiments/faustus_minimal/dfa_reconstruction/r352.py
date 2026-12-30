"""Select a length split using independent calibration flips only."""
import gzip
import json
import random
import time
from pathlib import Path
import sys
import numpy as np
from r351 import (RATES, Answer, clock, compile_weights, ct, excluded,
                  five_targets, os, setup, trial)


def predict(x,k):
    def rate(block):
        return (int(block.sum())+1)/(block.size+2)
    if k==0:
        return np.full(9,rate(x))
    return np.array([rate(x[:,:k])]*k+[rate(x[:,k:])]*(9-k))


def score(x,p):
    return round(float(((x-p)**2).sum()),12)


def split(x):
    return min(range(1,9),key=lambda k:score(x,predict(x,k)))


def factors(w):
    return np.rint(1e6*np.tanh(w/2000)**2).astype(np.int32)


def calibrate(x):
    tick = clock()
    counts = x.sum(0)
    weights = compile_weights((counts+1)/(len(x)+2))
    base = clock()
    priority = dict(L=np.ones(9,np.int32),C=factors(weights))
    converted = clock()
    train,valid = np.split(x,2)
    cut = split(train)
    losses = [score(valid,predict(train,k)) for k in (0,cut)]
    use = losses[1]<losses[0]
    gated = clock()
    k = split(x)
    pooled = compile_weights(predict(x,k))
    priority['P'] = factors(pooled)
    end = clock()
    rec = dict(counts=counts.tolist(),weights=weights.tolist(),pooled=pooled.tolist(),
               cut=cut,losses=losses,use=use,k=k,base=base-tick,convert=converted-base,
               gate=gated-converted,fit=end-gated)
    return weights,priority,rec


def main(root, so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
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
    meta, lib = setup(so, cpu, True)
    lib.acquire350.argtypes = [ct.c_void_p,ct.c_void_p,Answer,ct.c_void_p]
    lib.select348.argtypes = [ct.c_void_p]*4
    meta['excluded'] = len(seen)
    meta['fits'] = []
    with gzip.open(root/'tasks.jsonl.gz','xt',compresslevel=1) as dst:
        for seed in range(35201,35204):
            stream = five_targets(seed,seen)
            for i in range(256):
                key = seed*10000+i
                gold = next(stream)
                if i%16==0:
                    fits = {}
                    records = {}
                    for c,p in RATES.items():
                        for n in (16,64):
                            label = c+str(n)
                            start = clock()
                            x = np.random.default_rng(key+352000000).random((n,9))<p
                            duration = clock()-start
                            fits[label] = calibrate(x)
                            records[label] = dict(fits[label][2],data=duration)
                    meta['fits'].append(records)
                row = {}
                for label in random.Random(key+352).sample(list(fits),6):
                    weights,priority,_ = fits[label]
                    row[label] = trial(lib,key,gold,weights,priority,rates=RATES[label[0]],arms='LCP')
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
