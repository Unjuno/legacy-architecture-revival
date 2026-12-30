"""Cross reliability schedules while refreshing only the count calibrator."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time
import numpy as np
from r350 import Answer, clock, excluded, five_targets, setup, trial
from r348 import compile_weights

RATES = dict(H=[.01]*7+[.09]*2,V=[.09]*7+[.01]*2,U=[.05]*9)


def calibrate(seed,rates,old):
    start = clock()
    counts = (np.random.default_rng(seed).random((512,9))<rates).sum(0)
    weights = compile_weights((counts+1)/514)
    fitted = clock()
    factors = dict(L=np.ones(9,np.int32))
    costs = {}
    for a,w in [('C',weights),('P',old)]:
        tick = clock()
        factors[a] = np.rint(1e6*np.tanh(w/2000)**2).astype(np.int32)
        costs[a] = clock()-tick
    return weights,factors,dict(seed=seed,counts=counts.tolist(),weights=weights.tolist(),
                                fit=fitted-start,conversion=costs)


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
    meta, lib = setup(so, cpu, True)
    lib.acquire350.argtypes = [ct.c_void_p,ct.c_void_p,Answer,ct.c_void_p]
    lib.select348.argtypes = [ct.c_void_p]*4
    meta['excluded'] = len(seen)
    meta['old'] = [f['H'] for f in json.loads(Path('results/r348/meta.json').read_text())['fits']]
    meta['fits'] = []
    with gzip.open(root/'tasks.jsonl.gz','xt',compresslevel=1) as dst:
        for j,old in enumerate(meta['old']):
            seed = 35101+j
            fits = {c:calibrate(seed+10,rates,np.array(old['weights']['C'])) for c,rates in RATES.items()}
            meta['fits'].append({c:x[2] for c,x in fits.items()})
            stream = five_targets(seed,seen)
            for i in range(256):
                key = seed*10000+i
                gold = next(stream)
                row = {}
                for c in random.Random(key+351).sample('HVU',3):
                    weights,priority,_ = fits[c]
                    row[c] = trial(lib,key,gold,weights,priority,rates=RATES[c],arms='LCP')
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
