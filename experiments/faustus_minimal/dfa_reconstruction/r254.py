"""Cross acquisition width with reranking width under common noise."""
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
from r253 import caps, clock, compile_prefix, count, library, m, scan, update


def word_votes(pool):
    state = np.zeros((len(pool),511),np.uint8)
    tables = pool[:,1:]
    idx = np.arange(len(pool))[:,None]
    for level in range(8):
        lo = (1<<level)-1
        hi = 2*lo+1
        for b in range(2):
            state[:,hi+b:2*hi+1:2] = tables[idx,2*state[:,lo:hi]+b]
    return (tables[:,10,None]>>state)&1


def ask(pool,answer,stop=None):
    if stop is not None and stop(pool[:,0],4):
        return []
    vote = word_votes(pool)
    loss = pool[:,0].astype(int)
    trace = []
    for j in range(4):
        if j and stop is not None and stop(loss,4-j):
            break
        # Histogram by loss before applying arbitrary-precision likelihoods.
        margin = [0]*511
        for v in sorted(set(loss)):
            yes = vote[loss==v]
            balance = 2*yes.sum(0,dtype=np.int64)-len(yes)
            w = 19**int(loss.max()-v)
            margin = [old+w*x for old,x in zip(margin,balance.tolist())]
        q = min(range(511),key=lambda i:abs(margin[i]))
        y = answer(q,j)
        trace.append([q,y])
        loss += vote[:,q]!=y
    return trace


def task(lib,t):
    key = t['key']
    start = clock()
    pool = scan(lib,t['trace'])
    loss = update(pool,t['B']['trace']+t['A']['trace'])
    pool[:,0] = loss
    pool = pool[loss.argsort(kind='stable')]
    rec = dict(key=key,reconstruct_ns=clock()-start)
    rng = random.Random(key)
    flips = [int(rng.random()<.05) for _ in range(52)][48:]

    def answer(q,j):
        return m.accepts(*t['gold'],m.WORDS[q])^flips[j]

    order = random.Random(key)
    for n in order.sample(caps,4):
        start = clock()
        trace = ask(pool[:n],answer)
        arm = rec[n] = dict(trace=trace,ask_ns=clock()-start)
        for cap in order.sample([16,1024],2):
            arm[cap] = compile_prefix(key,pool[:cap],trace)
    target = bytes(t['gold'][0]+[t['gold'][1]])
    rank = next((i for i,p in enumerate(pool) if bytes(p[1:])==target),None)
    rec['target_index'] = rank
    for n in caps:
        for cap in (16,1024):
            a = rec[n][cap]
            table = bytes.fromhex(a['table'])
            a.update(hits=count(table,target,70),exact=table==target,included=rank in a['ids'])
    return rec


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    start = clock()
    lib = library(sys.argv[2])
    setup = clock()-start
    tasks = {t['key']:t for t in map(json.loads,open('results/r249/tasks/runs.jsonl'))}
    with open('results/r251/runs.jsonl') as source, (root/'runs.jsonl').open('x') as out:
        for r in map(json.loads,source):
            print(json.dumps(task(lib,tasks[r['key']])),file=out,flush=True)
            assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(dict(cpu=m.cpu_model_name(),python=sys.version,
        numpy=np.__version__,setup_ns=setup,cpu_s=time.process_time()),indent=2))
