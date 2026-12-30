"""Select among minimum-error five-state machines without further answers."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r181 import encode, m
from r212 import assist, consensus

clock = time.perf_counter_ns


def ties(pool, trace):
    assert np.array_equal(pool[1020:],pool[[0]*4])
    pool = pool[:1020]
    idx = np.arange(len(pool))
    delta = np.zeros((len(pool),5),np.int16)
    for q,y in trace:
        h = np.zeros(len(pool),np.uint8)
        for ch in m.WORDS[q]:
            h = pool[idx,2*h+(ch=='b')]
        delta[idx,h] += 1-2*y
    masks = (np.arange(1,31,dtype=np.int16)[:,None]>>np.arange(5))&1
    cost = delta@masks.T
    i,k = np.where(cost==cost.min())
    body = pool[i].copy()
    body[:,10] = k+1
    return body


def words(key,offset):
    rng = random.Random(key+offset)
    return [''.join(rng.choices('ab',k=70)) for _ in range(128)]


def choose(name,body,key,trace,weights):
    start = clock()
    if name=='F' or len(body)==1:
        idx = 0
    elif name=='S':
        idx = consensus(body)
    elif name=='N':
        w,v,b,c = weights
        z = np.maximum(encode(trace)@w+b,0)@v+c
        idx = assist(body,z.astype(float))
    else:
        probes = words(key,800000000)
        labels = np.array([[m.accepts(t[:10],t[10],x) for x in probes]
                           for t in map(bytes,body)],int)
        counts = labels.sum(0)
        idx = (labels@(2*counts-len(body))).argmax()
    table = bytes(body[idx])
    assert max(table[:10])<5 and 0<table[10]<31
    return dict(index=int(idx),table=table.hex(),ns=clock()-start)


def task(row,weights):
    key = row['key']
    test = words(key,900000000)
    assert set(test).isdisjoint(words(key,800000000))
    gold = row['gold']
    truth = bytes(m.accepts(*gold,x) for x in test)
    rec = dict(key=key,truth=truth.hex())
    rng = random.Random(key)
    for a in rng.sample('BAEL',4):
        arm = row['data'][a]
        pool = np.frombuffer(bytes.fromhex(arm['pool']),np.uint8).reshape(1024,11)
        start = clock()
        body = ties(pool,row['trace'])
        elapsed = clock()-start
        choices = {s:choose(s,body,key,row['trace'],weights) for s in rng.sample('FSVN',4)}
        for item in choices.values():
            raw = bytes.fromhex(item['table'])
            t = raw[:10],raw[10]
            labels = bytes(m.accepts(*t,x) for x in test)
            item.update(exact=bool(m.equivalent(t,gold)),labels=labels.hex(),
                        correct=sum(x==y for x,y in zip(labels,truth)))
        old = arm['arms']['J']['records']['1024']
        assert all(old[k]==choices['F'][k] for k in ('table','exact','correct'))
        rec[a] = dict(extract_ns=elapsed,ties=body.tobytes().hex(),choices=choices)
    return rec


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),loads={})
    with open('results/r294/tasks.jsonl') as src,(root/'tasks.jsonl').open('x') as dst:
        for i,row in enumerate(map(json.loads,src)):
            if i%128==0:
                seed = 18101+i//128
                start = clock()
                with np.load(f'results/r181/{seed}.npz') as f:
                    weights = tuple(f[f'arr_{j}'] for j in range(4))
                meta['loads'][seed] = clock()-start
            print(json.dumps(task(row,weights)),file=dst)
            assert time.process_time()<360
        assert i==383
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
