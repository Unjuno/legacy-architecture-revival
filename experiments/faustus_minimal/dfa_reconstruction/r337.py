"""Repeated queries under independent or persistent noise."""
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
from r325 import native,Answer
from r323 import scan,other
from r335 import widen


def task(lib,key,gold,arms="DRP"):
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    tick = clock()
    qs = panel+random.Random(key+1000000).sample(other,16)
    rng = random.Random(key)
    prefix = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs[:36]]
    state = rng.getstate()
    pool = scan(lib,prefix)
    n = int((pool[:,0]<=int(pool[0,0])+1).sum())
    row = dict(key=key,gold=gold,n=n,common=clock()-tick,pool=pool.tobytes().hex())
    for a in random.Random(key).sample(arms,len(arms)):
        start = clock()
        rng.setstate(state)
        trace = prefix.copy()
        cache = dict(prefix)
        def ask(q):
            y = m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)
            return cache.setdefault(q,y) if a=='P' else y
        sizes = np.empty(12,np.int32)
        if a=='D':
            def lazy(*args):
                return lib.acquire336(*args,sizes.ctypes.data)
            raw = native(lib,key,pool,trace,ask,acquire=lazy)
        else:
            order = list(range(511))
            random.Random(key+610000000).shuffle(order)
            order = np.array(order,np.int32)
            used = np.zeros(511,np.int32)
            used[qs[:36]] = 1
            instruction = ct.c_int(-1)
            fired = False
            @Answer
            def reply(q):
                nonlocal fired
                y = ask(q)
                if a in 'TU':
                    instruction.value = -1
                    if not fired and cache.setdefault(q,y)!=y:
                        fired = True
                        instruction.value = q if a=='T' else -2
                trace.append([q,y])
                return y
            args = (len(pool),pool.ctypes.data,order.ctypes.data,len(order),12,
                    reply,sizes.ctypes.data,used.ctypes.data)
            if a in 'TU':
                idx = lib.acquire338(*args,ct.byref(instruction))
            else:
                idx = lib.acquire337(*args)
            assert 0<=idx<len(pool) and len(trace)==48
            raw = bytes(pool[idx,1:])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        elapsed = clock()-built
        row[a] = dict(trace=trace,sizes=sizes.tolist(),active=built-start,execute=elapsed,model=raw.hex(),
                      labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)),
                      exact=bool(m.equivalent(model,gold)))
    return row


def main(root,so,conflict=False):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks','r320/tasks','r321/tasks','r322/tasks','r324/tasks','r332/tasks','r334/tasks','r336/tasks'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    with open("results/r317/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
    with open("results/r318/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
    for seed in range(32701,32704):
        with np.load(f'results/r327_retry/{seed}.npz') as data:
            seen.update(map(tuple,data['edges']))
    if conflict:
        with open('results/r337/tasks.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),excluded=len(seen),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode323.argtypes = [ct.c_int]+[ct.c_void_p]*3
    lib.acquire325.argtypes = [ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,Answer]
    lib.acquire336.argtypes = lib.acquire325.argtypes+[ct.c_void_p]
    lib.acquire337.argtypes = lib.acquire336.argtypes+[ct.c_void_p]
    if conflict:
        lib.acquire338.argtypes = lib.acquire337.argtypes+[ct.c_void_p]
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with (root/'tasks.jsonl').open('x') as dst:
        start,count,arms = (33801,512,'DRTU') if conflict else (33701,384,'DRP')
        for seed in range(start,start+3):
            stream = five_targets(seed,seen)
            for i in range(count):
                row = task(lib,seed*10000+i,next(stream),arms)
                print(json.dumps(row),file=dst,flush=True)
                assert time.process_time()<240
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
