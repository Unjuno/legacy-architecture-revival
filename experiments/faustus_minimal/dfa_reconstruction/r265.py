"""Freeze a conditional sample before preparing any serving examples."""
import ctypes as ct
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time
import numpy as np

from r263 import (callback, certificate, clock, excluded, five_targets, library,
                  m, selective)
from r264 import prepare


def screen(root,path):
    start = clock()
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261','r262','r263'):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    tick = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-tick
    with (root/'screen.jsonl').open('x') as log,(root/'selected.jsonl').open('x') as out:
        for seed in range(26501,26504):
            stream = five_targets(seed,seen)
            kept = 0
            for i in range(8000):
                key = seed*10000+i
                gold = next(stream)
                x = selective(lib,key,gold,certificate)
                n = int.from_bytes(bytes.fromhex(x['bank'])[:2],'little')
                assert n==0 or 2<=n<=16
                print(json.dumps(dict(key=key,gold=gold,n=n,questions=len(x['trace']),
                                      ns=x['ns'],reason=x['reason'])),file=log,flush=True)
                if n:
                    print(json.dumps(dict(key=key,gold=gold,short=x)),file=out,flush=True)
                    kept += 1
                assert time.process_time()<480
                if kept==256:
                    break
            assert kept==256
    meta = dict(cpu=m.cpu_model_name(),affinity=min(os.sched_getaffinity(0)),
                python=sys.version,numpy=np.__version__,setup_ns=setup,
                elapsed_ns=clock()-start,cpu_s=time.process_time(),
                rss_kib=resource.getrusage(0).ru_maxrss,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                cc=subprocess.getoutput('cc -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    root = Path(sys.argv[1])
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    if len(sys.argv)==3:
        screen(root,sys.argv[2])
    else:
        with (root/'selected.jsonl').open() as src,(root/'inputs.jsonl').open('x') as out:
            for row in map(json.loads,src):
                print(json.dumps(prepare(row)),file=out)
                assert time.process_time()<360
