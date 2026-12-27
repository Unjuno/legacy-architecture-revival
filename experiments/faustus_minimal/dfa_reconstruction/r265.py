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


def screen(root,path,*,fresh=False,defer=False,tiebreak=False):
    start = clock()
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261','r262','r263'):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    if fresh:
        with open('results/r265/screen.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    if defer:
        assert fresh
        with open('results/r267/screen.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    seeds = range(26701,26704) if fresh else range(26501,26504)
    if defer:
        seeds = range(26901,26904)
    if tiebreak:
        assert defer
        with open('results/r269/screen.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
        seeds = range(27001,27004)
    quota = 128 if fresh else 256
    tick = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-tick
    with (root/'screen.jsonl').open('x') as log,(root/'selected.jsonl').open('x') as out:
        for seed in seeds:
            stream = five_targets(seed,seen)
            kept = 0
            for i in range(8000):
                key = seed*10000+i
                gold = next(stream)
                x = selective(lib,key,gold,certificate,defer=defer)
                n = x["n"] if defer else int.from_bytes(bytes.fromhex(x['bank'])[:2],'little')
                assert n==0 or 2<=n<=16
                print(json.dumps(dict(key=key,gold=gold,n=n,questions=len(x['trace']),
                                      ns=x['ns'],reason=x['reason'])),file=log,flush=True)
                if n:
                    print(json.dumps(dict(key=key,gold=gold,short=x)),file=out,flush=True)
                    kept += 1
                assert time.process_time()<480
                if kept==quota:
                    break
            assert kept==quota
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
    if sys.argv[3:]==['--r270']:
        screen(root,sys.argv[2],fresh=True,defer=True,tiebreak=True)
    elif sys.argv[3:]==['--r269']:
        screen(root,sys.argv[2],fresh=True,defer=True)
    elif len(sys.argv)==3 or sys.argv[3:]==['--r267']:
        screen(root,sys.argv[2],fresh=len(sys.argv)==4)
    else:
        with (root/'selected.jsonl').open() as src,(root/'inputs.jsonl').open('x') as out:
            for row in map(json.loads,src):
                print(json.dumps(prepare(row)),file=out)
                assert time.process_time()<360
