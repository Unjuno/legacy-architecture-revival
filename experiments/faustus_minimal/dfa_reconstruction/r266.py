"""Compare identification strategies from the same frozen candidate set."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r254 import ask, word_votes
from r257 import clock, construct, count, m, update


def acquire(key,pool,answer,policy):
    if policy=='active':
        return ask(pool,answer)
    options = range(511)
    if policy=='disagree':
        yes = word_votes(pool).sum(0)
        options = np.flatnonzero((yes>0)&(yes<len(pool))).tolist()
        assert options
    qs = random.Random(key+800000000).choices(options,k=4)
    return [[q,answer(q,j)] for j,q in enumerate(qs)]


def task(r,policies=('active','uniform','disagree'),planner=acquire):
    key = r['key']
    x = r['short']
    target = bytes((*r['gold'][0],r['gold'][1]))
    rng = random.Random(key+600000000)
    noise = [int(rng.random()<.05) for _ in range(4)]

    def answer(q,j):
        return m.accepts(*r['gold'],m.WORDS[q])^noise[j]

    rec = dict(key=key,base_ns=x['total_ns'])
    for policy in random.Random(key).sample(policies,len(policies)):
        start = clock()
        pool = np.frombuffer(bytes.fromhex(x['final']),np.uint8).reshape(16,12)
        trace = planner(key,pool,answer,policy)
        asked = clock()
        loss = update(pool,trace)
        scored = clock()
        prep,comp,bank,table,_,_,_ = construct(key,pool,loss,16)
        assert len(table)==11 and max(table[:10])<5 and 0<table[-1]<31
        end = clock()
        rec[policy] = dict(trace=trace,table=table.hex(),bank=bank.hex(),
                           loss=loss.tolist(),hits=count(table,target,70),
                           exact=table==target,ask_ns=asked-start,score_ns=scored-asked,
                           pack_ns=prep,compile_ns=comp,total_ns=end-start)
    return rec


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with open('results/r265/selected.jsonl') as src,(root/'runs.jsonl').open('x') as out:
        for r in map(json.loads,src):
            print(json.dumps(task(r)),file=out,flush=True)
            assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(dict(cpu=m.cpu_model_name(),affinity=cpu,
        python=sys.version,numpy=np.__version__,cpu_s=time.process_time(),
        revision=subprocess.getoutput('git rev-parse HEAD')),indent=2))
