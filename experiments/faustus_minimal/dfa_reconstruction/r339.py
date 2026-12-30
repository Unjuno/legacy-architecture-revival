"""Inverse-supervised uncertainty priorities for fixed and adaptive questions."""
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
import sklearn
from r327 import encode,fit,forward


def train(j,root):
    seed = 32701+j
    archive = Path('results/r327_retry')
    data = json.loads((archive/'meta.json').read_text())['fits'][j]['data']
    start = clock()
    with np.load(archive/f'{seed}.npz') as f:
        tables = np.column_stack((f['edges'],f['masks'])).astype(np.uint8)
    y = predictions(tables)
    x = np.zeros(y.shape,np.float32)
    for i in range(len(x)):
        key = seed*10000+i
        q = panel+random.Random(key+1000000).sample(other,16)[:12]
        rng = random.Random(key)
        flips = np.array([int(rng.random()<.05) for _ in q])
        x[i,q] = 2*(y[i,q]^flips)-1
    prep = clock()-start
    weights,elapsed,loss = fit(x,y,33901+j)
    np.savez(root/f'{33901+j}.npz',*weights)
    return weights,dict(data=data,prep=prep,fit=elapsed,loss=loss,
                        bytes=sum(w.nbytes for w in weights))


def task(lib,key,gold,weights,batch=False,*,policies=None,pause=None):
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    start = clock()
    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    rng = random.Random(key)
    if pause:
        pause()
    prefix = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    state = rng.getstate()
    pool = scan(lib,prefix)
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    for q in qs:
        order.remove(q)
    row = dict(key=key,gold=gold,common=clock()-start,pool=pool.tobytes().hex())
    arms = 'LSBHQD' if batch else 'RLDH'
    arms = policies or arms
    for a in random.Random(key).sample(arms,len(arms)):
        tick = clock()
        rng.setstate(state)
        trace = prefix.copy()
        @Answer
        def reply(q):
            if pause and (len(trace)-36 in (0,4,8,11) if a in 'TW'
                          else (len(trace)-36) % {'Q':4,'U':3}.get(a,1)==0):
                pause()
            y = m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)
            trace.append([q,y])
            return y
        priority = np.array(order,np.int32)
        if a in 'LH':
            margin = abs(forward(encode(prefix),weights)-.5)
            priority = priority[np.argsort(margin[priority],kind='stable')]
        ranked = clock()
        if batch and a in 'SBHQTWU':
            idx = lib.batch340(pool.ctypes.data,priority.ctypes.data,len(priority),
                               {'Q':4,'U':3,'W':-1,'T':-2}.get(a,12),int(a!='S'),reply)
        elif a in 'RL':
            idx = lib.fixed339(pool.ctypes.data,priority.ctypes.data,reply)
        else:
            sizes = np.empty(12,np.int32)
            idx = lib.acquire336(1024,pool.ctypes.data,priority.ctypes.data,
                                 len(priority),12,reply,sizes.ctypes.data)
        assert 0<=idx<1024 and len(trace)==48
        raw = bytes(pool[idx,1:])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        rec = dict(rank=ranked-tick,select=built-ranked,execute=clock()-built,
                   trace=trace,model=raw.hex(),labels=labels.hex(),
                   correct=sum(x==y for x,y in zip(labels,truth)),
                   exact=bool(m.equivalent(model,gold)))
        row[a] = rec
    return row


def main(root,so,batch=False):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta,lib = setup(so,cpu,batch)
    seen = excluded(batch)
    meta['excluded'] = len(seen)
    meta.update(sklearn=sklearn.__version__,fits=[])
    with (root/'tasks.jsonl').open('x') as dst:
        for j in range(3):
            weights,info = train(j,root)
            meta['fits'].append(info)
            seed = (34001 if batch else 33901)+j
            stream = five_targets(seed,seen)
            for i in range(256):
                row = task(lib,seed*10000+i,next(stream),weights,batch)
                print(json.dumps(row),file=dst)
                assert time.process_time()<240
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


def excluded(batch):
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks','r320/tasks','r321/tasks','r322/tasks','r324/tasks','r332/tasks','r334/tasks','r336/tasks','r337/tasks','r338/tasks'):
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
    if batch:
        with open('results/r339/tasks.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    return seen


def setup(so,cpu,batch):
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode323.argtypes = [ct.c_int]+[ct.c_void_p]*3
    lib.acquire325.argtypes = [ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,Answer]
    lib.acquire336.argtypes = lib.acquire325.argtypes+[ct.c_void_p]
    lib.fixed339.argtypes = [ct.c_void_p,ct.c_void_p,Answer]
    if batch:
        lib.batch340.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int,Answer]
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    return meta,lib


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
