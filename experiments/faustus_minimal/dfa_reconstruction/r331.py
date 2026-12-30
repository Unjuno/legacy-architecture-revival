"""Exact integer evidence on a frozen R330 beam."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r181 import minimal
from r329 import beam, clock, endpoints, m, source, words
from r330 import evidence


def select(bank,trace,arm):
    q,y = np.array(trace).T
    bits = np.array([[int(m.WORDS[i][j]=='b') if j<len(m.WORDS[i]) else -1
                      for i in q] for j in range(8)])
    h = endpoints(bank,bits,y)
    masks = np.arange(32)
    errors = (((masks[None,:,None]>>h[:,None,:])&1)!=y).sum(2)
    if arm=='M':
        tables = np.column_stack((np.repeat(bank,32,axis=0),np.tile(masks,len(bank))))
        errors[~minimal(tables.astype(np.int64)).reshape(errors.shape)] = 49
    # 49 is the sentinel for an invalid mask.
    weight = [19**(48-i) for i in range(49)]+[0]
    totals = [sum(weight[e] for e in row) for row in errors.tolist()]
    best = totals.index(max(totals))
    if not totals[best]:
        return None,totals
    return bytes(bank[best])+bytes([errors[best].argmin()]),totals


def task(r):
    key = r['key']
    test = words(key,900000000)
    truth = bytes(m.accepts(*r['gold'],w) for w in test)
    start = clock()
    base,hist,counts = beam(key,r['trace'],None,'C',evidence)
    bank = hist[-1]
    cost = clock()-start
    row = dict(key=key,build=cost,bank=bank.tobytes().hex(),counts=counts)
    for a in random.Random(key).sample('BEM',3):
        tick = clock()
        raw,totals = (base,[]) if a=='B' else select(bank,r['trace'],a)
        fallback = raw is None
        raw = raw or base
        assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        elapsed = clock()-built
        row[a] = dict(select=built-tick,execute=elapsed,model=raw.hex(),labels=labels.hex(),
                      fallback=fallback,totals=totals,exact=bool(m.equivalent(model,r['gold'])),
                      correct=sum(x==y for x,y in zip(labels,truth)))
    return row


def main(root):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'))
    with (source/'tasks.jsonl').open() as f,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,f)):
            if i%448>=256:
                print(json.dumps(task(r)),file=dst,flush=True)
                assert time.process_time()<180
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]))
