"""Active and uniform observations over immutable R295 tie sets."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r295 import clock, m, words


def predictions(body):
    state = np.zeros((len(body),511),np.uint8)
    idx = np.arange(len(body))[:,None]
    for level in range(8):
        first = 2**level-1
        parent = state[:,first:2*first+1]
        for bit in range(2):
            state[:,2*first+1+bit:4*first+3:2] = body[idx,2*parent+bit]
    return (body[:,10,None]>>state)&1


def query(raw,trace,key,active,answer):
    start = clock()
    body = np.frombuffer(bytes.fromhex(raw),np.uint8).reshape(-1,11)
    loss = np.zeros(len(body),int)
    available = sorted(set(range(511))-{q for q,_ in trace})
    random.Random(key+610000000).shuffle(available)
    if active and len(body)>1:
        votes = predictions(body)
    setup = clock()-start
    steps = []
    for j in range(8):
        tick = clock()
        top = loss==loss.min()
        if active and top.sum()>1:
            gap = np.abs(2*votes[top].sum(0,dtype=int)-top.sum())
            q = available.pop(int(gap[available].argmin()))
        else:
            q = available.pop(0)
        asked = clock()
        y = answer(q,j)
        replied = clock()
        if active and len(body)>1:
            pred = votes[:,q]
        else:
            pred = np.array([m.accepts(t[:10],t[10],m.WORDS[q]) for t in map(bytes,body)])
        loss += pred!=y
        selected = int(loss.argmin())
        table = bytes(body[selected])
        assert max(table[:10])<5 and 0<table[10]<31
        steps.append(dict(q=q,y=y,index=selected,ask=asked-tick,
                          oracle=replied-asked,update=clock()-replied))
    return dict(setup=setup,steps=steps)


def task(source,row):
    key = row['key']
    assert key==source['key']
    rng = random.Random(key+620000000)
    flips = [int(rng.random()<.05) for _ in range(8)]

    def answer(q,j):
        return m.accepts(*source['gold'],m.WORDS[q])^flips[j]

    test = words(key,900000000)
    truth = bytes.fromhex(row['truth'])
    rec = dict(key=key)
    for arm in random.Random(key).sample(['ED','ER','LD','LR'],4):
        raw = row[arm[0]]['ties']
        result = query(raw,source['trace'],key,arm[1]=='D',answer)
        pool = bytes.fromhex(raw)
        for n in (1,4,8):
            item = result['steps'][n-1]
            pos = item['index']*11
            model = pool[pos:pos+10],pool[pos+10]
            labels = bytes(m.accepts(*model,x) for x in test)
            item.update(exact=bool(m.equivalent(model,source['gold'])),
                        correct=sum(a==b for a,b in zip(labels,truth)),labels=labels.hex())
        rec[arm] = result
    return rec


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    with open('results/r294/tasks.jsonl') as a,open('results/r295/tasks.jsonl') as b, \
            (root/'tasks.jsonl').open('x') as dst:
        for i,(src,row) in enumerate(zip(map(json.loads,a),map(json.loads,b),strict=True)):
            print(json.dumps(task(src,row)),file=dst)
            assert time.process_time()<360
        assert i==383
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
