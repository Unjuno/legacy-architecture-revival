"""Matched-log structure reconstruction."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r324 import trial, m, panel, words, clock
from r325 import native, Answer
from r324 import scan, other, predictions
from r313 import expit, encode, draw, search


def supply(lib,key,gold,adaptive):
    start = clock()
    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    rng = random.Random(key)
    def ask(q):
        return m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)
    if not adaptive:
        qs += random.Random(key+326000000).sample(sorted(set(range(511))-set(qs)),12)
    trace = [[q,ask(q)] for q in qs]
    if not adaptive:
        return trace,None,clock()-start
    bank = tier(lib,trace)
    raw = native(lib,key,bank,trace,ask)
    return trace,raw,clock()-start


def tier(lib,trace):
    pool = scan(lib,trace)
    return pool[pool[:,0]<=int(pool[0,0])+1]


def construct(lib,a,key,trace,raw,weights):
    if a=='C':
        if raw is None:
            bank = tier(lib,trace[:36])
            q,y = np.array(trace[36:]).T
            loss = bank[:,0]+(predictions(bank[:,1:])[:,q]!=y).sum(1)
            raw = bytes(bank[loss.argmin(),1:])
        return raw,{}
    if a in 'DG':
        w,v,b,c = weights
        t = bytes(draw(expit(np.maximum(encode(trace)@w+b,0)@v+c),None)[0])
        if a=='D':
            return t,{}
    u = np.random.default_rng(key+313000000).random((4,15))
    starts = [bytes(x[:10]) for x in draw(np.ones(55),u)]
    if a=='G':
        starts[0] = t[:10]
    rec,_ = search(starts,'W',trace)
    rec['starts'] = [s.hex() for s in starts]
    return bytes.fromhex(rec.pop('model')),rec


def task(lib,r,weights):
    key,gold = r['key'],r['gold']
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    row = dict(key=key,gold=gold)
    order = random.Random(key+326)
    for condition in order.sample('FA',2):
        trace,raw,cost = supply(lib,key,gold,condition=='A')
        if condition=='A':
            assert trace==r['A']['trace'] and raw.hex()==r['A']['model']
        group = row[condition] = dict(trace=trace,supply=cost)
        for a in order.sample('CDGU',4):
            tick = clock()
            t,rec = construct(lib,a,key,trace,raw,weights)
            assert len(t)==11 and max(t[:10])<5 and t[-1]<32
            model = t[:10],t[-1]
            built = clock()
            labels = bytes(m.accepts(*model,x) for x in test)
            rec.update(build=built-tick,execute=clock()-built,model=t.hex(),
                       labels=labels.hex(),exact=bool(m.equivalent(model,gold)),
                       correct=sum(x==y for x,y in zip(labels,truth)))
            group[a] = rec
    return row


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode323.argtypes = [ct.c_int]+[ct.c_void_p]*3
    lib.acquire325.argtypes = [ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,Answer]
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    meta['load'] = []
    with open('results/r324/tasks.jsonl') as src,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,src)):
            if i%512>=64:
                continue
            if i%512==0:
                tick = clock()
                with np.load(f'results/r181/{18101+i//512}.npz') as f:
                    weights = tuple(f[f'arr_{j}'] for j in range(4))
                meta['load'].append(clock()-tick)
            print(json.dumps(task(lib,r,weights)),file=dst,flush=True)
            assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
