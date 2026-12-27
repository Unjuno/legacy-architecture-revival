"""Change only question priority while keeping the bank and final scorer fixed."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time
import numpy as np
from r348 import Answer, RATES, clock, excluded, five_targets, m, other, panel, scan, setup, words


def factors(fit):
    result = {'L':np.ones(9,np.int32)}
    result['S'] = result['L']
    fit['conversion'] = {}
    for a in 'CM':
        tick = clock()
        w = np.array(fit['weights'][a])
        result[a] = np.rint(1e6*np.tanh(w/2000)**2).astype(np.int32)
        fit['conversion'][a] = clock()-tick
    return result


def trial(lib,key,gold,weights,priority,*,rates=RATES['H'],arms='LSCM'):
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    tick = clock()
    rng = random.Random(key)
    trace = []

    @Answer
    def reply(q):
        word = m.WORDS[q]
        y = m.accepts(*gold,word)^int(rng.random()<rates[len(word)])
        trace.append([q,y])
        return y

    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    for q in qs:
        reply(q)
    bank = scan(lib,trace)
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    for q in qs:
        order.remove(q)
    assert len(order)==475
    state = rng.getstate()
    prefix = trace.copy()
    row = dict(key=key,gold=gold,common=clock()-tick,pool=bank.tobytes().hex())
    for a in random.Random(key+350).sample(arms,len(arms)):
        start = clock()
        trace = prefix.copy()
        rng.setstate(state)
        ordered = sorted(order,key=lambda q:len(m.WORDS[q])) if a=='S' else order
        ids = np.array(ordered,np.int32)
        j = lib.acquire350(bank.ctypes.data,ids.ctypes.data,reply,priority[a].ctypes.data)
        assert 0<=j<1024 and len(trace)==48
        acquired = clock()
        x = np.asarray(trace,np.int32)
        visits = ct.c_int()
        k = lib.select348(bank.ctypes.data,x.ctypes.data,weights.ctypes.data,ct.byref(visits))
        assert 0<=k<1024
        raw = bytes(bank[k,1:])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        end = clock()
        row[a] = dict(trace=trace,acquire=acquired-start,select=built-acquired,execute=end-built,
                      model=raw.hex(),labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)),
                      exact=bool(m.equivalent(model,gold)))
    trace = prefix.copy()
    rng.setstate(state)
    ids = np.array(order,np.int32)
    sizes = np.empty(12,np.int32)
    j = lib.acquire336(1024,bank.ctypes.data,ids.ctypes.data,475,12,reply,sizes.ctypes.data)
    assert j>=0 and trace==row['L']['trace']
    return row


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
    meta, lib = setup(so, cpu, True)
    lib.acquire350.argtypes = [ct.c_void_p,ct.c_void_p,Answer,ct.c_void_p]
    lib.select348.argtypes = [ct.c_void_p]*4
    meta['excluded'] = len(seen)
    meta['fits'] = [f['H'] for f in json.loads(Path('results/r348/meta.json').read_text())['fits']]
    with gzip.open(root/'tasks.jsonl.gz','xt',compresslevel=1) as dst:
        for j,fit in enumerate(meta['fits']):
            seed = 35001+j
            weights = np.array(fit["weights"]["C"],np.int32)
            priority = factors(fit)
            stream = five_targets(seed,seen)
            for i in range(512):
                row = trial(lib,seed*10000+i,next(stream),weights,priority)
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<240
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
