"""Cross sequential query and final selection banks on the same observations."""
import gzip
import json
import os
from pathlib import Path
import random
import sys
import time

from r339 import clock, excluded, five_targets, setup, task


import numpy as np
from r339 import panel, other, m, words, scan, Answer
from r245 import rerank


def acquire(lib,bank,trace,n,rng,gold):
    available = list(range(511))
    random.Random(rng[0]+610000000).shuffle(available)
    for q,_ in trace:
        available.remove(q)
    order = np.array(available,np.int32)
    sizes = np.empty(n,np.int32)

    @Answer
    def reply(q):
        y = m.accepts(*gold,m.WORDS[q]) ^ int(rng[1].random()<.05)
        trace.append([q,y])
        return y

    j = lib.acquire336(len(bank),bank.ctypes.data,order.ctypes.data,len(order),
                       n,reply,sizes.ctypes.data)
    assert 0<=j<len(bank)
    return bytes(bank[j,1:])


def trial(lib,key,gold):
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    tick = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    prefix = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    state = rng.getstate()
    banks = {'F':scan(lib,prefix)}
    row = dict(key=key,gold=gold,common=clock()-tick)
    for a in random.Random(key+346).sample('FR',2):
        start = clock()
        trace = prefix.copy()
        rng.setstate(state)
        if a=='R':
            acquire(lib,banks['F'],trace,4,(key,rng),gold)
            before = clock()
            banks['R'] = scan(lib,trace)
            row['rescan'] = clock()-before
        t = acquire(lib,banks[a],trace,48-len(trace),(key,rng),gold)
        assert len(t)==11 and max(t[:10])<5 and 0<t[10]<31 and len(trace)==48
        built = clock()
        labels = bytes(m.accepts(t[:10],t[10],w) for w in test)
        end = clock()
        row[a] = trace
        row[a+a] = dict(build=built-start,execute=end-built,model=t.hex(),
                        labels=labels.hex(),correct=sum(x==y for x,y in zip(labels,truth)),
                        exact=bool(m.equivalent((t[:10],t[10]),gold)))
    assert row['F'][:40]==row['R'][:40]
    for a,b,n in [('F','R',40),('R','F',36)]:
        ids,_ = rerank(banks[b],row[a][n:])
        t = bytes(banks[b][ids[0],1:])
        labels = bytes(m.accepts(t[:10],t[10],w) for w in test)
        row[a+b] = dict(model=t.hex(),labels=labels.hex(),
                        correct=sum(x==y for x,y in zip(labels,truth)),
                        exact=bool(m.equivalent((t[:10],t[10]),gold)))
    row['banks'] = {a:b.tobytes().hex() for a,b in banks.items()}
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
    meta, lib = setup(so, cpu, True)
    meta['excluded'] = len(seen)
    with gzip.open(root/'tasks.jsonl.gz', 'xt', compresslevel=1) as dst:
        for seed in range(34601, 34604):
            stream = five_targets(seed, seen)
            for i in range(512):
                key = seed*10000+i
                gold = next(stream)
                row = trial(lib,key,gold)
                print(json.dumps(row,separators=(',',':')),file=dst)
                assert time.process_time()<240
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
