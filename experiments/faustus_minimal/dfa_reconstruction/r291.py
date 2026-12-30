"""Matched passive acquisition and table deployment."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from scipy.special import expit
from r181 import draw, encode
from r212 import assist, consensus
from r228 import exclusions, five_targets, m, other, panel, scan

clock = time.perf_counter_ns


def select(a, trace, pool, weights):
    start = clock()
    if a in 'AD':
        w,v,b,c = weights
        z = np.maximum(encode(trace)@w+b,0)@v+c
    generated = clock()
    if a=='D':
        table = bytes(draw(expit(z),None)[0])
    elif a=='F':
        table = bytes(pool[0,1:])
    else:
        ties = pool[pool[:,0]==pool[0,0],1:]
        idx = consensus(ties) if a=='C' else assist(ties,z.astype(float))
        table = bytes(ties[idx])
    built = clock()
    assert len(table)==11 and max(table[:10])<5 and table[10]<32
    return dict(table=table.hex(),forward=generated-start,decode=built-generated,
                check=clock()-built,serve=[])


def task(lib,fn,weights,key,gold):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    acquired = clock()
    pool = scan(lib,trace)
    scanned = clock()
    rng = random.Random(key+900000000)
    words = [rng.randbytes(70).translate(b'ab'*128) for _ in range(1024)]
    arms = {a:select(a,trace,None if a=='D' else pool,weights)
            for a in rng.sample('FCAD',4)}
    truth = bytes(m.accepts(*gold,x.decode()) for x in words)
    buf = (ct.c_uint8*1024)()
    for a,r in arms.items():
        raw = bytes.fromhex(r['table'])
        model = raw[:10],raw[10]
        labels = bytes(m.accepts(*model,x.decode()) for x in words)
        r.update(exact=m.equivalent(model,gold),correct=sum(x==y for x,y in zip(labels,truth)))
        r['labels'] = np.packbits(np.frombuffer(labels,np.uint8)).tobytes().hex()
    for _ in range(5):
        for a in rng.sample('FCAD',4):
            r = arms[a]
            raw = bytes.fromhex(r['table'])
            ct.memset(buf,255,1024)
            start_call = clock()
            status = fn(99,raw,words,buf)
            r['serve'].append(clock()-start_call)
            assert status==0 and list(buf)==np.unpackbits(np.frombuffer(bytes.fromhex(r['labels']),np.uint8)).tolist()
    return dict(key=key,gold=gold,trace=trace,acquire=acquired-start,scan=scanned-acquired,
                ties=int(sum(pool[:,0]==pool[0,0])),arms=arms,
                truth=np.packbits(np.frombuffer(truth,np.uint8)).tobytes().hex())


def main(root,search,reader):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    with open('results/r286/B/inputs.jsonl') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),fits={})
    start = clock()
    fn = ct.PyDLL(reader).direct290
    fn.argtypes = [ct.c_int,ct.c_char_p,ct.py_object,ct.c_void_p]
    meta['reader'] = clock()-start
    start = clock()
    lib = ct.CDLL(search)
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    assert lib.build223(1)==84723248
    meta['catalogue'] = clock()-start
    old = json.loads(Path('results/r181/meta.json').read_text())
    with (root/'tasks.jsonl').open('x') as dst:
        for seed in range(29101,29104):
            fit = seed-11000
            start = clock()
            with np.load(f'results/r181/{fit}.npz') as data:
                weights = tuple(data[f'arr_{j}'] for j in range(4))
            meta['fits'][seed] = dict(load=clock()-start,data=old['data_ns'],
                                      fit=old['fits'][str(fit)]['ns'])
            targets = five_targets(seed,seen)
            for i in range(128):
                rec = task(lib,fn,weights,seed*1000+i,next(targets))
                print(json.dumps(rec),file=dst)
                assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),*sys.argv[2:])
