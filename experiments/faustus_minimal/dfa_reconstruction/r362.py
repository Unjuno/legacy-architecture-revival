"""R362: prefix-only dispatch."""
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


from r352 import calibrate


def fit_route(rows):
    tick = clock()
    hist = np.array([np.frombuffer(bytes.fromhex(r['Cbank']['pool']),np.uint8)[::12]
                     for r in rows],np.int16)
    delta = np.clip([r['A']['acquire']-r['L']['acquire'] for r in rows],-500000,500000)
    best = (0,-1,0)
    for slack in range(5):
        value = delta @ (hist<=hist[:,:1]+slack)
        idx = int(value.argmin())
        best = min(best,(int(value[idx]),slack,idx+1))
    return dict(objective=best[0],slack=best[1],rank=best[2],ns=clock()-tick)


def trial(lib,key,gold,weights,priority,rule,*,rates=RATES['H'],arms='ALD',offset=962000000,order_override=None):
    test = words(key,offset)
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
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    for q in qs:
        order.remove(q)
    assert len(order)==475
    state = rng.getstate()
    prefix = trace.copy()
    row = dict(key=key,gold=gold,common=clock()-tick)
    tick = clock()
    bank = scan(lib,prefix)
    row['Cbank'] = dict(retrieve=clock()-tick,pool=bank.tobytes().hex())
    for a in (order_override or random.Random(key+362).sample(arms,len(arms))):
        retrieved = clock()
        trace = prefix.copy()
        rng.setstate(state)
        ids = np.array(order,np.int32)
        args = (bank.ctypes.data,ids.ctypes.data,reply,priority['C'].ctypes.data)
        route = a
        if a=='D':
            rank = rule['rank']
            route = 'A' if rank and bank[rank-1,0]<=int(bank[0,0])+rule['slack'] else 'L'
            row['route'] = route
        if route=='L':
            x = np.asarray(prefix,np.int32)
            count = ct.c_int()
            j = lib.acquire361(*args,x.ctypes.data,weights.ctypes.data,ct.byref(count))
        else:
            x = np.asarray(prefix,np.int32)
            j = lib.acquire360(*args,x.ctypes.data,weights.ctypes.data)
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
        row[a] = dict(trace=trace,acquire=acquired-retrieved,select=built-acquired,execute=end-built,
                      model=raw.hex(),labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)),
                      exact=bool(m.equivalent(model,gold)))
    row['materialized'] = count.value
    if order_override=='L':
        return row
    assert all(row['A'][k]==row['L'][k]==row['D'][k] for k in ('trace','model','labels','exact','correct'))
    return row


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


    lib.decode359.argtypes = [ct.c_void_p]*4
    lib.acquire360.argtypes = lib.acquire350.argtypes+[ct.c_void_p]*2
    lib.acquire361.argtypes = lib.acquire360.argtypes+[ct.c_void_p]
    for n in (356,357,358,359,360):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    with gzip.open('results/r361/tasks.jsonl.gz','rt') as f:
        history = list(map(json.loads,f))
    assert len(history)==768
    seen.update(tuple(r['gold'][0]) for r in history)
    rule = meta['rule'] = fit_route(history)
    (root/'rule.json').write_text(json.dumps(rule,indent=2))
    del history
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for seed in range(36201,36204):
            stream = five_targets(seed,seen)
            for i in range(256):
                key = seed*10000+i
                gold = next(stream)
                row = {}
                if i%16==0:
                    tick = clock()
                    flips = np.random.default_rng(key+362000000).random((64,9))<RATES['H']
                    elapsed = clock()-tick
                    w,p,fit = calibrate(flips)
                    row['fit'] = fit
                    row['cal'] = elapsed+fit['base']+fit['convert']
                row.update(trial(lib,key,gold,w,p,rule))
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<240
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
