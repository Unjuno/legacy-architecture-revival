"""Paired fork workers, one fresh native index per sequence."""
import ctypes as ct
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import resource
import subprocess
import sys

import numpy as np
from r298 import clock, m, other, panel, query, words


def task(r,decode,*,fresh=False):
    key,gold = r['key'],r['gold']
    test = words(key,900000000)
    tick = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    noise = random.Random(key+620000000)
    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^int(noise.random()<.05)
    obs = clock()
    x = np.array(trace,np.int32)
    pool = np.empty((1024,12),np.uint8)
    stats = np.zeros(6,np.int32)
    assert decode(3,0,x.ctypes.data,pool.ctypes.data,stats.ctypes.data)==1024
    loss = pool[:,0]-pool[0,0]
    body,n = pool[loss<=1,1:].copy(),int(sum(loss==0))
    ready = clock()
    steps = query(body,n,trace,key,'W',answer,None)['steps']
    t = bytes(body[steps[-1]['index']])
    assert len(t)==11 and max(t[:10])<5 and 0<t[-1]<31
    model = t[:10],t[-1]
    built = clock()
    labels = bytes(m.accepts(*model,w) for w in test)
    end = clock()
    if fresh:
        detail = dict(trace=trace,steps=[[s['q'],s['y'],s['index']] for s in steps],
                      model=t.hex(),labels=labels.hex())
        return dict(key=key,observe=obs-tick,scan=ready-obs,active=built-ready,
                    execute=end-built,digest=hashlib.sha256(pool).hexdigest()),pool.tobytes(),detail
    ref = r['arms']['A']
    assert trace==r['trace'][:40] and t.hex()==ref['model'] and labels.hex()==ref['labels']
    def transcript(seq):
        return [(s['q'],s['y'],s['index']) for s in seq]
    assert transcript(steps)==transcript(ref['steps'])
    return dict(key=key,observe=obs-tick,scan=ready-obs,active=built-ready,
                execute=end-built,digest=hashlib.sha256(pool).hexdigest()),pool.tobytes()


def worker(arm,so,group,fresh=False):
    start = clock()
    lib = ct.CDLL(so)
    if arm=='P':
        fixed = np.array(panel,np.int32)
        assert fixed.shape==(24,)
        lib.build314.argtypes = [ct.c_void_p]
        lib.build314.restype = ct.c_size_t
        capacity = lib.build314(fixed.ctypes.data)
        decode = lib.decode314
    else:
        lib.build223.restype = ct.c_size_t
        capacity = lib.build223(1)
        decode = lib.decode225
    decode.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    setup = clock()-start
    assert capacity>0
    rows,raw,*details = zip(*(task(r,decode,fresh=fresh) for r in group))
    peak = int(next(x.split()[1] for x in Path('/proc/self/status').read_text().splitlines()
                    if x.startswith('VmHWM:')))
    result = dict(setup=setup,capacity=capacity,peak=peak,rows=rows)
    return (result,raw,details[0]) if fresh else (result,raw)


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),python=sys.version,affinity=cpu,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    rows = list(map(json.loads,Path('results/r313/tasks.jsonl').read_text().splitlines()))
    assert len(rows)==384
    ctx = mp.get_context('fork')
    with (root/'runs.jsonl').open('x') as dst:
        for i in range(24):
            pair = dict(order='PF' if i%2==0 else 'FP')
            outputs = []
            for arm in pair['order']:
                with ctx.Pool(1) as proc:
                    pair[arm],raw = proc.apply(worker,(arm,so,rows[16*i:16*i+16]))
                outputs.append(raw)
                usage = resource.getrusage(resource.RUSAGE_CHILDREN)
                assert usage.ru_utime+usage.ru_stime<600
            assert outputs[0]==outputs[1]
            print(json.dumps(pair),file=dst,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
