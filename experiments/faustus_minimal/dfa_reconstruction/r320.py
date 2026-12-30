"""Matched ninth reply conditional on an observable tie."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r317 import EXTRA, acquire, clock, exclusions, five_targets, m, panel, prepare, words


def resolve(arm,key,loss,votes,answer):
    start = clock()
    tied = np.flatnonzero(loss==loss.min())
    idx = int(tied[0])
    extra = []
    if len(tied)>1:
        order = list(range(511))
        random.Random(key+320000000).shuffle(order)
        q = order[0]
        if arm=='T':
            margin = abs(2*votes[tied].sum(0,dtype=int)-len(tied))
            q = order[int(margin[order].argmin())]
            assert margin[q]<len(tied)
        y = answer(q,8)
        matched = tied[votes[tied,q]==y]
        if len(matched):
            idx = int(matched[0])
        extra = [q,y]
    return idx,extra,clock()-start


def task(lib,key,gold):
    r,bank,flips = prepare(lib,key,gold)
    tick = clock()
    noise = random.Random(key+620000000)
    for bit in flips:
        assert bit==int(noise.random()<.05)
    flips.append(int(noise.random()<.05))
    ninth_setup = clock()-tick
    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^flips[j]
    for a in random.Random(key).sample('NW',2):
        rec,loss,votes = acquire(bank[:r[a.lower()]],r['trace'],key,answer,retain=True)
        r[a] = rec
        if a=='N':
            narrow = loss,votes
    r['ties'] = int(sum(narrow[0]==narrow[0].min()))
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    for a in random.Random(key+1).sample('NWTR',4):
        base = r['W' if a=='W' else 'N']
        idx,extra,cost = base['steps'][-1][2],[],0
        if a in 'TR':
            idx,extra,cost = resolve(a,key,*narrow,answer)
            cost += ninth_setup
        tick = clock()
        raw = bytes(bank[idx,1:])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
        model = raw[:10],raw[10]
        labels = bytes(m.accepts(*model,x) for x in test)
        elapsed = clock()-tick
        r['arms'][a] = dict(index=idx,extra=extra,resolve=cost,execute=elapsed,
                            model=raw.hex(),labels=labels.hex(),exact=bool(m.equivalent(model,gold)),
                            correct=sum(x==y for x,y in zip(labels,truth)))
    r['bank'] = bank.tobytes().hex()
    return r


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    with open("results/r317/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
    with open("results/r318/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),excluded=len(seen),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode314.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with (root/'tasks.jsonl').open('x') as dst:
        for block in range(32001,32004):
            stream = five_targets(block,seen)
            for i in range(384):
                print(json.dumps(task(lib,block*1000+i,next(stream))),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
