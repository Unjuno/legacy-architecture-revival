"""Earlier observation exits on the native acquisition path."""
from r275 import adapter
from r273 import excluded, five_targets
import ctypes as ct
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch
import numpy as np
import r260
from r273 import build, callback, clock, library, m

class Finished(Exception):
    pass


def route(lib,key,gold,gap,stages=(40,44,48)):
    query = r260.query
    scan = r260.scan
    trace,checks = [],[]

    def check(pool,loss):
        if len(trace) not in stages:
            return
        best = int(loss.argmin())
        first,second = map(int,np.partition(loss,1)[:2])
        checks.append([len(trace),first,second,boundary])
        if min(second,boundary)-first>=gap:
            raise Finished(pool[best,1:].tobytes())

    def initial(lib,obs):
        nonlocal boundary
        trace.extend(obs)
        pool = scan(lib,obs)
        boundary = int(pool[-1,0])
        check(pool,pool[:,0])
        return pool

    def extend(lib,a,key,pool,answer):
        loss,info = query(lib,a,key,pool,answer)
        trace.extend(info['trace'])
        check(pool,loss)
        return loss,info

    boundary = None
    with patch.object(r260,'scan',initial if gap else scan), patch.object(
            r260,'query',extend if gap else query):
        start = clock()
        try:
            e,x = build(lib,None,key,gold,'direct')
            table = bytes.fromhex(x['table'])
            trace = e['trace']+e['extra']
            exit_at = None
        except Finished as done:
            table = done.args[0]
            exit_at = len(trace)
        assert len(table)==11 and max(table[:10])<5 and 0<table[10]<31
        elapsed = clock()-start
    return dict(table=table.hex(),trace=trace,checks=checks,exit_at=exit_at,ns=elapsed)


def design(isolated):
    if isolated=="r282":
        return 28301,256,(0,),(),('r280','r281','r282')
    if isolated:
        return 28101,1024,(0,2),(44,),('r280',)
    return 28001,512,(0,2,4),(40,44,48),()


def exclusions(isolated,prior):
    seen = excluded()
    if isolated=='r282':
        for p in Path('results/r176').glob('1760?.jsonl'):
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,p.open()) if r['target'] is None)
        for cycle in (178,179,180,183):
            with open(f'results/r{cycle}/tasks.jsonl') as src:
                seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    for name in ('r240','r242','r249/tasks','r260','r261','r262','r263','r273','r276','r277','r278','r279',*prior):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    for name in ('r265','r267','r269','r270'):
        with open('results/'+name+'/screen.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    return seen


def main(root,path,extra,isolated=False):
    first,n,gaps,stages,prior = design(isolated)
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions(isolated,prior)
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    start = clock()
    native,fallbacks = adapter(extra)
    load = clock()-start
    with (root/'runs.jsonl').open('x') as out:
        for seed in range(first,first+3):
            stream = five_targets(seed,seen)
            for i in range(n):
                key = seed*10000+i
                gold = next(stream)
                j = (seed+i)%len(gaps)
                rec = dict(key=key,gold=gold,arms={})
                with patch.object(r260,'ask',native):
                    for gap in gaps[j:]+gaps[:j]:
                        rec['arms'][gap] = route(lib,key,gold,gap,stages)
                ref = rec['arms'][0]
                for x in rec['arms'].values():
                    assert x['trace']==ref['trace'][:len(x['trace'])]
                    if not x['exit_at']:
                        assert x['table']==ref['table'] and x['trace']==ref['trace']
                print(json.dumps(rec),file=out,flush=True)
                assert time.process_time()<480
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,load_ns=load,cpu_s=time.process_time(),fallbacks=len(fallbacks),
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    assert sys.argv[4:] in ([],['--r281'])
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3],bool(sys.argv[4:]))
