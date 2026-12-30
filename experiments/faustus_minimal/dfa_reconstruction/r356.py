"""R356: one-start intervention under fixed search."""
from pathlib import Path
import ctypes as ct
import gzip
import json
import os
import random
import sys
import time

import numpy as np
from r345 import equivalents, propose, draw, search

from r350 import excluded, Answer, clock, five_targets, m, RATES, setup, trial, words
from r352 import calibrate



def evaluate(row,nets,src):
    key,gold,trace = row['key'],row['gold'],row['C']
    bank = np.frombuffer(bytes.fromhex(src['pool']),np.uint8).reshape(1024,12)
    base = bytes.fromhex(src['C']['model'])
    variants = equivalents(*gold)
    test = words(key,956000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    for a in random.Random(key+356).sample('USTJKB',6):
        tick = clock()
        if a=='J':
            u = np.random.default_rng(key+313000000).random((4,15))
            starts = [bytes(x[:10]) for x in draw(np.ones(55),u)]
            starts[0] = base[:10]
            rec,models = search(starts,'W',trace)
            rec['starts'] = [x.hex() for x in starts]
            raw = bytes.fromhex(rec.pop('model'))
        else:
            raw,rec,models = propose(None,key,'G' if a in 'ST' else a,
                                     trace,bank,base,nets.get(a))
        assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
        model = raw[:10],raw[10]
        start = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        end = clock()
        if a!='B':
            rec['covered'] = not variants.isdisjoint(models)
        rec.update(model=raw.hex(),labels=labels.hex(),
                   correct=sum(x==y for x,y in zip(labels,truth)),
                   exact=bool(m.equivalent(model,gold)),
                   build=start-tick+(src['C']['select'] if a in 'JB' else 0),
                   execute=end-start)
        row['pred'][a] = rec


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

    with gzip.open('results/r355/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta.update(excluded=len(seen),loads={'S':[],'T':[]})
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(35601,35604):
            stream = five_targets(seed,seen)
            nets = {}
            for a in 'ST':
                tick = clock()
                with np.load(f'results/r355/{a}{seed-100}.npz') as f:
                    nets[a] = tuple(f.values())
                meta['loads'][a].append(clock()-tick)
            for i in range(256):
                key = seed*10000+i
                gold = next(stream)
                row = dict(key=key,gold=gold,pred={})
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+356000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                src = trial(lib,key,gold,w,p,arms='LC')
                row.update(common=src['common'],C=src['C']['trace'],acq=src['C']['acquire'])
                row['pool'] = src['pool']
                evaluate(row,nets,src)
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<360
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
