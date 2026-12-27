"""Paired decisions conditional on the same first 47 observations."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r317 import EXTRA,clock,exclusions,five_targets,m,panel,prepare,words,predictions
from r320 import resolve


def prefix(bank,trace,key,answer):
    loss = bank[:,0].astype(int)
    votes = predictions(bank[:,1:])
    available = sorted(set(range(511))-{q for q,_ in trace})
    random.Random(key+610000000).shuffle(available)
    steps = []
    for j in range(7):
        q = weighted(loss,votes,available)
        available.remove(q)
        y = answer(q,j)
        loss += votes[:,q]!=y
        steps.append([q,y,int(loss.argmin())])
    return steps,loss,votes,available


def weighted(loss,votes,available):
    gap = loss-loss.min()
    weight = 19*(gap==0)+(gap==1)
    margin = abs(2*(weight@votes)-weight.sum())
    return available[int(margin[available].argmin())]


def finish(a,key,loss,votes,available,answer):
    if a in 'FR' and (loss==loss.min()).sum()>1:
        idx,extra,_ = resolve('T' if a=='F' else 'R',key,loss,votes,lambda q,j:answer(q,7))
        return idx,[extra]
    q = weighted(loss,votes,available)
    y = answer(q,7)
    final = loss+(votes[:,q]!=y)
    if a=='T':
        idx,extra,_ = resolve('T',key,final,votes,answer)
        return idx,[[q,y]]+([extra] if extra else [])
    return int(final.argmin()),[[q,y]]


def task(lib,key,gold):
    r,pool,flips = prepare(lib,key,gold)
    start = clock()
    bank = pool[:r['n']]
    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^flips[j]
    steps,loss,votes,available = prefix(bank,r['trace'],key,answer)
    r['prefix'] = clock()-start
    r['steps'] = steps
    r['ties'] = int(sum(loss==loss.min()))
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    for a in random.Random(key).sample('NFRT',4):
        tick = clock()
        if a=='T':
            noise = random.Random(key+620000000)
            for _ in range(8):
                noise.random()
            flips.append(int(noise.random()<.05))
        idx,extra = finish(a,key,loss,votes,available,answer)
        raw = bytes(bank[idx,1:])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[-1]<31
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,x) for x in test)
        elapsed = clock()-built
        r['arms'][a] = dict(index=idx,extra=extra,finish=built-tick,execute=elapsed,
                            model=raw.hex(),labels=labels.hex(),exact=bool(m.equivalent(model,gold)),
                            correct=sum(x==y for x,y in zip(labels,truth)))
    r['bank'] = bank.tobytes().hex()
    return r


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks','r320/tasks'):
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
        for block in range(32101,32104):
            stream = five_targets(block,seen)
            for i in range(384):
                print(json.dumps(task(lib,block*1000+i,next(stream))),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
