"""Time native paths and compare fresh-process output and high water marks."""
import ctypes as ct
import json, random, subprocess, sys, time
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
matched = sys.argv[4:]==['--r234']
certified = sys.argv[-1]=='--r282'
source = Path('results/r232') if matched else root
first,size,length = (28301,256,70) if certified else (23201,256,70) if matched else (18701,128,69)
if certified:
    import os
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
lib = ct.CDLL(sys.argv[2])
for f in (lib.classify5,lib.soft5):
    f.argtypes = [ct.c_void_p,ct.c_char_p,ct.c_uint,ct.c_void_p]
    f.restype = ct.c_int
acquired = list(map(json.loads,(source/'acquired.jsonl').open()))
clock = time.perf_counter_ns
for block,seed in enumerate(range(first,first+3)):
    fit = np.load(root/f'{seed}.npz')
    weights,best = fit['weights'],fit['best']
    payload = {k:bytearray() for k in 'ASHD'}
    expected = {k:bytearray() for k in payload}
    inputs = bytearray()
    with (root/f'{seed}.jsonl').open('x') as fh:
        for i in range(size):
            key = seed*1000+i
            rng = random.Random(key+500000000)
            raw = bytes(rng.choices(b'ab',k=length*64))
            inputs.extend(raw)
            w = weights[best[i],i]
            start = clock()
            t = w[:50].reshape(2,5,5).argmax(2).T.ravel()
            hard = np.array([*t,sum(1<<j for j in range(5) if w[50+j]>=.5)],np.uint8)
            hard_ns = clock()-start
            models = dict(A=weights[0,i],S=w,H=hard,D=np.array(acquired[size*block+i]['model'],np.uint8))
            for k,v in models.items():
                payload[k].extend(v.tobytes())
            buf = (ct.c_uint8*64)()
            order = rng.sample('ASHD',4)
            samples,outputs = [],{}
            for j in range(4):
                for k in order[j:]+order[:j]:
                    f = lib.soft5 if k in 'AS' else lib.classify5
                    ptr = models[k].ctypes.data
                    start = clock()
                    for _ in range(16):
                        if f(ptr,raw,length,buf): raise ValueError(k)
                    samples.append([k,clock()-start])
                    assert outputs.setdefault(k,list(buf))==list(buf)
            for k,v in outputs.items():
                expected[k].extend(v)
            print(json.dumps(dict(key=key,hard=hard.tolist(),hard_ns=hard_ns,
                                  samples=samples,outputs=outputs)),file=fh)
    peaks = []
    for j in range(3):
        for k in 'ASHD'[j:]+'ASHD'[:j]:
            run = subprocess.run([sys.argv[3],k],input=payload[k]+inputs,capture_output=True,check=True)
            assert run.stdout==expected[k]
            peaks.append([k,int(run.stderr)])
    with (root/f'{seed}.peak').open('x') as fh:
        json.dump(peaks,fh)
