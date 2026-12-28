"""Time live batched acquisition through scalar predictions on R374 tasks."""
import ctypes as ct
import gzip
import itertools
import json
import os
from pathlib import Path
import random
import sys
import time
from types import SimpleNamespace
import numpy as np
from r339 import m, panel, other, scan, setup, words
from r352 import calibrate, RATES

clock = time.perf_counter_ns
pointer = ct.POINTER(ct.c_int)
Batch = ct.CFUNCTYPE(ct.c_int,ct.c_int,pointer,pointer)


def run(lib,solver,key,gold,test,w,factors,a,delay,*,banks=None,selector=None):
    start = clock()
    rng = random.Random(key)
    trace,waits,sizes = [],[],[]

    def request(ids):
        t = clock()
        if delay:
            time.sleep(delay/1e6)
        waits.append(clock()-t)
        sizes.append(len(ids))
        answers = []
        for q in ids:
            word = m.WORDS[q]
            y = m.accepts(*gold,word)^int(rng.random()<RATES['H'][len(word)])
            trace.append([q,y])
            answers.append(y)
        return answers

    @Batch
    def deliver(n,ids,dst):
        try:
            for j,y in enumerate(request(ids[:n])):
                dst[j] = y
            return 0
        except Exception:
            return -1

    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    request(qs)
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    for q in qs:
        order.remove(q)
    if selector is not None:
        for _ in range(2):
            request(selector(trace,order,factors))
        rc = 0
    else:
        pool = scan(SimpleNamespace(decode323=lib.decode364),trace)
        x = np.array(trace,np.int32)
        ids = np.array(order,np.int32)
        rc = lib.rounds375({'M':1,'A':0,'B':2}[a],pool.ctypes.data,ids.ctypes.data,deliver,
                           factors.ctypes.data,x.ctypes.data,w.ctypes.data)
    if rc or len(trace)!=48:
        raise RuntimeError('batch failed')
    acquired = clock()
    raw = np.empty(11,np.uint8)
    x = np.array(trace,np.int32)
    cost = solver.solve375(x.ctypes.data,w.ctypes.data,raw.ctypes.data)
    model = raw.tobytes()
    built = clock()
    labels = bytes(m.accepts(model[:10],model[10],word) for word in test)
    end = clock()
    if banks is not None and selector is None:
        banks.append(pool.tobytes())
    return dict(a=a,delay_us=delay,sizes=sizes,wait_ns=waits,trace=trace,
                model=model.hex(),cost=cost,labels=labels.hex(),total=end-start,
                supply=acquired-start,build=built-acquired,execute=end-built)


def main(root,so,worker):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta,lib = setup(so,cpu,True)
    solver = bind(lib,worker,meta)
    meta['cal'] = []
    rng = random.Random(375)
    with gzip.open('results/r374/tasks.jsonl.gz','rt') as src, gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for group in range(24):
            rows = [json.loads(next(src)) for _ in range(16)]
            tick = clock()
            flips = np.random.default_rng(rows[0]['key']+374000000).random((64,9))<RATES['H']
            elapsed = clock()-tick
            w,p,fit = calibrate(flips)
            meta['cal'].append(elapsed+fit['base']+fit['convert'])
            for r in rng.sample(rows,4):
                key = r['key']
                test = words(key,974000000)
                order = list(itertools.product('AM',[0,110,350,3000]))
                shuffle = random.Random(key+375)
                samples = []
                for rep in range(3):
                    shuffle.shuffle(order)
                    for a,delay in order:
                        rec = run(lib,solver,key,r['gold'],test,w,p['C'],a,delay)
                        samples.append(dict(rep=rep,**rec))
                print(json.dumps(dict(key=key,samples=samples),separators=(',',':')),file=dst)
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


def bind(lib,worker,meta):
    tick = clock()
    solver = ct.CDLL(worker)
    solver.solve375.argtypes = [ct.c_void_p]*3
    lib.decode364.argtypes = lib.decode323.argtypes
    lib.rounds375.argtypes = [ct.c_int,ct.c_void_p,ct.c_void_p,Batch]+[ct.c_void_p]*3
    meta['setup'] += clock()-tick
    return solver


if __name__=='__main__':
    main(Path(sys.argv[1]),*sys.argv[2:])
