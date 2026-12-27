"""Adaptive question panels with a common frozen candidate bank."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time
import numpy as np
from r346 import acquire
from r339 import Answer, clock, excluded, five_targets, m, other, panel, scan, setup, words


def query(lib,key,bank,prefix,rng,gold,arm):
    short = list(range(511))
    random.Random(key+610000000).shuffle(short)
    for q,_ in prefix:
        short.remove(q)
    extra = random.Random(key+347000000).sample(range(65536),475)
    mix = random.Random(key+348000000)
    merged = []
    for j,q in enumerate(short):
        pair = [q,511+j]
        merged.extend(pair if mix.randrange(2) else pair[::-1])
    order = np.array(dict(S=short,M=merged[:475],E=merged)[arm],np.int32)
    codes = np.array(extra,np.uint16)
    sizes = np.empty(12,np.int32)
    trace = []

    @Answer
    def reply(q):
        w = m.WORDS[q] if q<511 else format(extra[q-511],'016b').translate(TRANS)
        y = m.accepts(*gold,w)^int(rng.random()<.05)
        trace.append([w,y])
        return y

    j = lib.acquire347(len(bank),bank.ctypes.data,order.ctypes.data,len(order),
                       12,reply,sizes.ctypes.data,codes.ctypes.data)
    assert 0<=j<len(bank) and len(trace)==12
    return bytes(bank[j,1:]),trace


TRANS = str.maketrans('01','ab')


def trial(lib,key,gold):
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    tick = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    prefix = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    state = rng.getstate()
    bank = scan(lib,prefix)
    row = dict(key=key,gold=gold,common=clock()-tick,prefix=prefix,pool=bank.tobytes().hex())
    for arm in random.Random(key+347).sample('SME',3):
        start = clock()
        rng.setstate(state)
        if arm=='S':
            log = prefix.copy()
            t = acquire(lib,bank,log,12,(key,rng),gold)
            trace = [[m.WORDS[q],y] for q,y in log[36:]]
        else:
            t,trace = query(lib,key,bank,prefix,rng,gold,arm)
        assert len(t)==11 and max(t[:10])<5 and 0<t[10]<31
        built = clock()
        labels = bytes(m.accepts(t[:10],t[10],w) for w in test)
        end = clock()
        row[arm] = dict(build=built-start,execute=end-built,trace=trace,model=t.hex(),
                        labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)),
                        exact=bool(m.equivalent((t[:10],t[10]),gold)))
    rng.setstate(state)
    t,trace = query(lib,key,bank,prefix,rng,gold,'S')
    assert t.hex()==row['S']['model'] and trace==row['S']['trace']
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
    meta, lib = setup(so, cpu, True)
    lib.acquire347.argtypes = lib.acquire336.argtypes+[ct.c_void_p]
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz', 'xt', compresslevel=1) as dst:
        for seed in range(34701, 34704):
            stream = five_targets(seed, seen)
            for i in range(384):
                key = seed*10000+i
                gold = next(stream)
                row = trial(lib,key,gold)
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<240
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
