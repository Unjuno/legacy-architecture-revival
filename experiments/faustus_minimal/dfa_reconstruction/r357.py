"""R357: frozen proposal sets with calibrated selection."""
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




def rank(models,j,b,trace,w):
    # One extra row to score the independent fallback.
    ordered = sorted(models)+[b]
    tables = np.frombuffer(b''.join(ordered),np.uint8).reshape(-1,11)
    idx = np.arange(len(tables))[:,None]
    q,y = np.array(trace).T
    state = np.zeros((len(tables),48),np.uint8)
    for level in range(8):
        bits = np.array([int(m.WORDS[k][level]=='b') if level<len(m.WORDS[k])
                         else -1 for k in q])
        state = np.where(bits<0,state,tables[idx,2*state+bits])
    wrong = ((tables[:,10,None]>>state)&1)!=y
    costs = wrong@np.array([w[len(m.WORDS[k])] for k in q],np.int64)
    best = int(costs[:-1].argmin())
    pos = ordered.index(j)
    if costs[pos]==costs[best]:
        best = pos
    return ordered[best],list(map(int,[costs[pos],costs[best],costs[-1]]))


def evaluate(row,w,base,old=None):
    key,gold,trace = row['key'],row['gold'],row['C']
    test = words(key,957000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    tick = clock()
    u = np.random.default_rng(key+313000000).random((4,15))
    starts = [bytes(x[:10]) for x in draw(np.ones(55),u)]
    starts[0] = base[:10]
    rec,models = search(starts,'W',trace)
    j = bytes.fromhex(rec['model'])
    done = clock()
    winner,cost = rank(models,j,base,trace,w)
    fallback = winner if cost[1]<cost[2] else base
    end = clock()
    rec.update(covered=not equivalents(*gold).isdisjoint(models),starts=[x.hex() for x in starts])
    if old:
        assert all(old[k]==v for k,v in rec.items())
    row.update(search=done-tick,rank=end-done,cost=cost,frontier=rec)
    for a in random.Random(key).sample('BJWF',4):
        raw = dict(B=base,J=j,W=winner,F=fallback)[a]
        assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
        model = raw[:10],raw[10]
        start = clock()
        labels = bytes(m.accepts(*model,x) for x in test)
        row['pred'][a] = dict(execute=clock()-start,model=raw.hex(),labels=labels.hex(),
            correct=sum(x==y for x,y in zip(labels,truth)),exact=bool(m.equivalent(model,gold)))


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

    with gzip.open('results/r356/tasks.jsonl.gz','rt') as src, gzip.open(root/'replay.gz','xt') as dst:
        for old in map(json.loads,src):
            seen.add(tuple(old['gold'][0]))
            if 'fit' in old:
                w = old['fit']['weights']
            row = dict(key=old['key'],gold=old['gold'],C=old['C'],pred={})
            evaluate(row,w,bytes.fromhex(old['pred']['B']['model']),old['pred']['J'])
            print(json.dumps(row,separators=(',',':')),file=dst)
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(35701,35704):
            stream = five_targets(seed,seen)
            for i in range(256):
                key = seed*10000+i
                gold = next(stream)
                row = dict(key=key,gold=gold,pred={})
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+357000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                src = trial(lib,key,gold,w,p,arms='LC')
                row.update(common=src['common'],C=src['C']['trace'],acq=src['C']['acquire'])
                row['pool'] = src['pool']
                row['select'] = src['C']['select']
                evaluate(row,w,bytes.fromhex(src['C']['model']))
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
