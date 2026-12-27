"""Acquire one answer after freezing the minimum-loss machines."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r332 import beam,clock,evidence,m,panel,predictions,words
from r326 import other
from r329 import score


def prepare(key,gold):
    qs = panel+random.Random(key+1000000).sample(other,16)[:12]
    qs += random.Random(key+326000000).sample(sorted(set(range(511))-set(qs)),12)
    rng = random.Random(key)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs[:-1]]
    def answer(q):
        return m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)
    return trace,qs[-1],answer


def build(key,trace):
    _,history,_ = beam(key,trace,None,'C',evidence,width=512)
    edges = history[-1]
    q,y = np.array(trace).T
    bits = np.array([[int(m.WORDS[i][j]=='b') if j<len(m.WORDS[i]) else -1
                      for i in q] for j in range(8)])
    loss,masks = score(edges,bits,y)
    machines = np.column_stack((edges,masks)).astype(np.uint8)
    return machines,machines[loss==loss.min()]


def choose(key,trace,tied,default):
    if len(tied)==1:
        return default
    available = sorted(set(range(511))-{q for q,y in trace})
    random.Random(key+333000000).shuffle(available)
    yes = predictions(tied).sum(0,dtype=int)
    split = np.minimum(yes,len(tied)-yes)
    q = available[int(split[available].argmax())]
    return q if split[q] else default


def task(r):
    key,gold = r['key'],r['gold']
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    row = dict(key=key)
    tick = clock()
    bank,tied = build(key,r['trace'][:47])
    row['build'] = clock()-tick
    row['bank'] = bank.tobytes().hex()
    indexed = np.frombuffer(bytes.fromhex(r['I']['bank']),np.uint8).reshape(-1,12)[:,1:]
    q,y = np.array(r['trace'][:47]).T
    loss = (predictions(indexed)[:,q]!=y).sum(1)
    banks = dict(W=tied,I=indexed[loss==loss.min()])
    for a in random.Random(key).sample(['WR','WT','IR','IT'],4):
        tied = banks[a[0]]
        start = clock()
        trace,default,answer = prepare(key,gold)
        q = default if a[1]=='R' else choose(key,trace,tied,default)
        y = answer(q)
        raw = next((bytes(t) for t in tied if m.accepts(t[:10],int(t[10]),m.WORDS[q])==y),
                   bytes(tied[0]))
        assert len(raw)==11 and max(raw[:10])<5 and raw[-1]<32
        model = raw[:10],raw[-1]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        elapsed = clock()-built
        assert trace==r['trace'][:47]
        if a=='IR':
            assert raw.hex()==r['I']['model']
        row[a] = dict(acquire=built-start,execute=elapsed,ties=len(tied),reply=[q,y],
                      model=raw.hex(),labels=labels.hex(),exact=bool(m.equivalent(model,gold)),
                      correct=sum(x==y for x,y in zip(labels,truth)))
    return row


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'))
    with open('results/r332/tasks.jsonl') as f,(root/'tasks.jsonl').open('x') as dst:
        for r in map(json.loads,f):
            print(json.dumps(task(r)),file=dst,flush=True)
            assert time.process_time()<180
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
