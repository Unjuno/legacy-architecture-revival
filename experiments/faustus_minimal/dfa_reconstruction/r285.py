"""Standalone three-probe extension of the initial 40 observations."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r240 import panel, other
from r250 import construct
from r260 import scan
from r264 import ARMS, deploy, prepare
from r273 import callback, clock, five_targets, library, m
from r280 import exclusions


def load(path):
    lib = library(path)
    lib.three285.argtypes = [ct.c_void_p,callback]+[ct.c_void_p]*3
    return lib


def acquire(lib,key,gold,*,weighted=False):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)

    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)

    trace = [[q,answer(q,i)] for i,q in enumerate(qs)]
    pool = scan(lib,trace)
    scanned = clock()
    extra = np.empty((3,2),np.int32)
    stats = np.zeros(3,np.int32)
    loss = np.empty(1024,np.uint8)
    fn = lib.weighted286 if weighted else lib.three285
    winner = fn(pool.ctypes.data,callback(answer),extra.ctypes.data,
                          stats.ctypes.data,loss.ctypes.data)
    assert winner==loss.argmin()
    trace.extend(extra.tolist())
    return trace,pool,loss.astype(int),scanned-start,clock()-scanned


def build_record(lib,source,key,gold,*,weighted=False):
    trace,pool,loss,initial,extra = acquire(lib,source,gold,weighted=weighted)
    start = clock()
    pack,compile_ns,bank,table,*_ = construct(key,pool,loss,16)
    assert len(table)==11 and max(table[:10])<5 and 0<table[10]<31
    total = initial+extra+(clock()-start)
    ids = loss.argsort(kind='stable')[:16]
    top = pool[ids]
    top[:,0] = loss[ids]
    short = dict(bank=bank.hex(),table=table.hex(),final=top.tobytes().hex(),total_ns=total)
    rec = prepare(dict(key=key,gold=gold,short=short))
    rec.update(gold=gold,trace=trace,final=short['final'],source=source,
               initial_ns=initial,extra_ns=extra,pack_ns=pack,compile_ns=compile_ns)
    return rec


def main(root,path):
    root.mkdir()
    seen = exclusions('r282',('r280','r281','r282','r282_retry'))
    start = clock()
    lib = load(path)
    setup = clock()-start
    with (root/'inputs.jsonl').open('x') as dst:
        for seed in range(28501,28504):
            stream = five_targets(seed,seen)
            for i in range(768):
                gold = next(stream)
                source = seed*10000+i
                key = (seed+10100)*1000+i
                rec = build_record(lib,source,key,gold)
                print(json.dumps(rec),file=dst)
                assert time.process_time()<600
    meta = dict(cpu=m.cpu_model_name(),affinity=min(os.sched_getaffinity(0)),python=sys.version,
                numpy=np.__version__,setup_ns=setup,cpu_s=time.process_time(),
                compiler=subprocess.getoutput('cc -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    root = Path(sys.argv[1])
    if len(sys.argv)==3:
        main(root,sys.argv[2])
    else:
        deploy(root,sys.argv[2],sys.argv[3],int(sys.argv[4]),ARMS,768)
