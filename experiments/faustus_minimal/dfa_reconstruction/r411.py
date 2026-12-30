"""Paired remeasurement with optional early termination."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from r410 import base,measure


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    base.lib = ct.CDLL(sys.argv[2])
    base.lib.losses.argtypes = [ct.c_void_p]*4
    base.lib.losses.restype = None
    meta = dict(cpu=base.m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                revision=subprocess.getoutput('git rev-parse HEAD'),gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for key,gold,bank,trace,w,_ in base.read(410,Path(sys.argv[3]) if len(sys.argv)>3 else None):
            words = base.words(key,981000000)
            rng = random.Random(key+411)
            runs = [measure(bank,trace,w,a,s,key,gold,words) for s in range(40901,40904)
                    for a in rng.sample('CAG',3)]
            print(json.dumps(dict(key=key,runs=runs)),file=dst)
