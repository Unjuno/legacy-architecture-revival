"""Time R409 and first-minimum construction plus identical deployment."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
from r409 import base,trial


def measure(bank,trace,w,arm,seed,key,gold,words):
    start = clock()
    if arm=='C':
        t = base.features((key,None,bank,trace,w),True)
        ns = clock()-start
        record = [arm,seed,-1,-1,t.hex(),ns,ns]
    else:
        record = trial(bank,trace,w,arm,seed,key,gold)
        t = bytes.fromhex(record[4])
    built = clock()
    labels = bytes(base.m.accepts(t[:10],t[10],x) for x in words)
    end = clock()
    return record+[labels.hex(),end-built,end-start]


if __name__=='__main__':
    root = Path(sys.argv[1])
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    with (root/'policy_meta.json').open('x') as dst:
        print(json.dumps(dict(affinity=cpu,revision=subprocess.getoutput('git rev-parse HEAD'))),file=dst)
    with gzip.open(root/'policies.jsonl.gz','xt') as dst, gzip.open(root/'tasks.jsonl.gz') as src:
        for row in map(json.loads,src):
            key = row['key']
            gold = bytes(row['gold'][0]+[row['gold'][1]])
            bank = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12)
            trace = np.array(next(z['trace'] for z in row['runs'] if z['arm']=='H'),np.int32)
            w = np.array(row['w'],np.int32)
            words = base.words(key,981000000)
            rng = random.Random(key+410)
            runs = [measure(bank,trace,w,a,s,key,gold,words) for s in range(40901,40904)
                    for a in rng.sample('CATR',4)]
            print(json.dumps(dict(key=key,runs=runs)),file=dst)
