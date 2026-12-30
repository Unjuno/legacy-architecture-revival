"""Matched compiler and isolated packed-distance measurements."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r250 import clock, construct, costs, m, pack, predictions

ARMS = ('reference','packed','scalar','grouped')


def packed(votes,weights):
    masks = [int.from_bytes(row.tobytes(),'little') for row in np.packbits(votes,axis=1)]
    w = weights.tolist()
    return [sum(v*(a^b).bit_count() for b,v in zip(masks,w)) for a in masks]


def library(path):
    lib = ct.CDLL(path)
    for fn in (lib.costs247,lib.grouped272):
        fn.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_char_p,ct.c_void_p]
    lib.costs247.restype = None
    return lib


def native(lib,name,tables,levels,words):
    assert tables.flags.c_contiguous and tables.dtype==np.uint8
    assert tables.shape==(len(levels),11) and 0<len(levels)<=16 and len(words)==256*70
    loss = np.ascontiguousarray(levels,np.uint8)
    parts = np.empty((len(loss),2),np.uint64)
    fn = lib.costs247 if name=='scalar' else lib.grouped272
    status = fn(tables.ctypes.data,loss.ctypes.data,len(loss),words,parts.ctypes.data)
    if status:
        raise ValueError(status)
    return [int(lo)+(int(hi)<<64) for lo,hi in parts]


def compile_bank(lib,name,key,pool,loss):
    if name=='reference':
        return construct(key,pool,loss,16)[2:4]
    ids = loss.argsort(kind='stable')
    ids = ids[loss[ids]<=loss[ids[0]]+12]
    tables = np.ascontiguousarray(pool[ids,1:])
    levels = loss[ids]
    weights = 19**(levels[-1]-levels)
    bank = pack(tables,weights)
    k = 0
    if len(bank)>13:
        rng = random.Random(key+400000000)
        if name=='packed':
            bits = np.array(rng.choices([0,1],k=256*70),np.uint8).reshape(256,70)
            risk = packed(predictions(tables,bits),weights)
        else:
            words = bytes(rng.choices(b'ab',k=256*70))
            risk = native(lib,name,tables,levels,words)
        k = risk.index(min(risk))
    return bank,tables[k].tobytes()


def measure(lib,r,x,i):
    key = r['key']
    assert key==x['key']
    ref = x['active']
    pool = np.frombuffer(bytes.fromhex(r['short']['final']),np.uint8).reshape(16,12)
    loss = np.array(ref['loss'],int)
    samples,scoring = [],[]
    for j in range(4):
        first = (i+j)%4
        for name in ARMS[first:]+ARMS[:first]:
            start = clock()
            bank,table = compile_bank(lib,name,key,pool,loss)
            samples.append((name,clock()-start))
            assert bank.hex()==ref['bank'] and table.hex()==ref['table']
    risk = []
    if len(bank)>13:
        _,_,_,_,tables,levels,_ = construct(key,pool,loss,16)
        weights = 19**(levels[-1]-levels)
        rng = random.Random(key+400000000)
        bits = np.array(rng.choices([0,1],k=256*70),np.uint8).reshape(256,70)
        words = bytes(random.Random(key+400000000).choices(b'ab',k=256*70))
        assert words==(bits+97).tobytes()
        votes = predictions(tables,bits)
        risk = costs(votes,weights)[1].tolist()
        for name in ('scalar','grouped'):
            assert native(lib,name,tables,levels,words)==risk
        for j in range(4):
            for mode in ((i+j)%2,1-(i+j)%2):
                start = clock()
                result = packed(votes,weights) if mode else costs(votes,weights)[1]
                scoring.append((mode,clock()-start))
                assert list(result)==risk
    return dict(key=key,samples=samples,scoring=scoring,risk=risk,table=table.hex())


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    lib = library(sys.argv[2])
    with open('results/r270/selected.jsonl') as a,open('results/r270/runs.jsonl') as b, \
         (root/'runs.jsonl').open('x') as out:
        for i,(r,x) in enumerate(zip(map(json.loads,a),map(json.loads,b),strict=True)):
            print(json.dumps(measure(lib,r,x,i)),file=out,flush=True)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                cpu_s=time.process_time(),revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
