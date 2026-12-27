"""Nested direct and compiled catalogue policies. Shadow queries isolated."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r298 import build, clock, exclusions, five_targets, m, other, panel, words
from r296 import predictions
from r250 import construct


def task(lib,fn,key,gold):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    observed = clock()
    body,n,sat = build(lib,'C',trace,None,None)
    loss = (np.arange(len(body))>=n).astype(int)
    built = clock()
    steps = []
    for j in range(9):
        tick = clock()
        idx = int(loss.argmin())
        direct = bytes(body[idx])
        assert len(direct)==11 and max(direct[:10])<5 and 0<direct[10]<31
        selected = clock()
        gap = int(np.partition(loss,1)[1]-loss[idx]) if len(loss)>1 else None
        checked = clock()
        steps.append(dict(direct=direct.hex(),gap=gap,select=selected-tick,
                          check=checked-selected,loss=loss.copy()))
        if j==8:
            break
        tick = clock()
        if j==0:
            votes = predictions(body)
            available = sorted(set(range(511))-set(qs))
            random.Random(key+610000000).shuffle(available)
            noise = random.Random(key+620000000)
        delta = loss-loss.min()
        weight = 19*(delta==0)+(delta==1)
        margin = abs(2*(weight@votes)-weight.sum())
        q = available.pop(int(margin[available].argmin()))
        asked = clock()
        y = m.accepts(*gold,m.WORDS[q])^int(noise.random()<.05)
        answered = clock()
        loss += votes[:,q]!=y
        steps[-1].update(q=q,y=y,ask=asked-tick,oracle=answered-asked,update=clock()-answered)
    for step in steps:
        loss = step.pop('loss')
        tick = clock()
        pool = np.column_stack((loss.astype(np.uint8),body))
        pack,compile_ns,bank,t,*_ = construct(key,pool,loss,16)
        assert len(t)==11 and max(t[:10])<5 and 0<t[10]<31
        step.update(convert=clock()-tick,pack=pack,compile=compile_ns,compiled=t.hex(),bank=bank.hex())
    test = words(key,900000000)
    raw = ''.join(test).encode()
    truth = bytes(m.accepts(*gold,x) for x in test)
    buf = (ct.c_uint8*64)()
    routes = [(j,k) for j in range(9) for k in ('direct','compiled')]
    random.Random(key).shuffle(routes)
    for j,k in routes:
        t = bytes.fromhex(steps[j][k])
        labels = bytearray()
        times = []
        for batch in (raw[:4480],raw[4480:]):
            tick = clock()
            for _ in range(16):
                if fn(99,t,batch,buf):
                    raise ValueError(key)
            times.append(clock()-tick)
            labels.extend(buf)
        assert labels==bytes(m.accepts(t[:10],t[10],x) for x in test)
        steps[j][k+'_eval'] = dict(labels=labels.hex(),times=times,
                                    correct=sum(x==y for x,y in zip(labels,truth)))
    return dict(key=key,gold=gold,trace=trace,body=body.tobytes().hex(),n=n,saturated=sat,
                observe=observed-start,build=built-observed,steps=steps,truth=truth.hex())


def main(root,search,reader):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in ('r286/B/inputs','r291/tasks','r292/tasks','r293/tasks','r294/tasks',
                 'r282_retry/runs','r285/inputs','r298/tasks'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    start = clock()
    fn = ct.CDLL(reader).vote188
    fn.argtypes = [ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]
    lib = ct.CDLL(search)
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    assert lib.build223(1)==84723248
    meta = dict(setup_ns=clock()-start,cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,
                compiler=subprocess.getoutput('cc -dumpfullversion'),numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'))
    with (root/'tasks.jsonl').open('x') as dst:
        for seed in range(30001,30004):
            stream = five_targets(seed,seen)
            for i in range(128):
                print(json.dumps(task(lib,fn,seed*1000+i,next(stream))),file=dst)
                assert time.process_time()<600
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),*sys.argv[2:])
