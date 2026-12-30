"""Three complete builds per fresh topology, no ambiguity screening."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

import numpy as np
from r263 import callback, certificate, clock, excluded, five_targets, library, m, selective
from r266 import ask, count, update
from r272 import compile_bank, library as compiler

ARMS = ['reference','grouped','direct']


def build(lib,native,key,gold,name):
    start = clock()
    initial = selective(lib,key,gold,certificate,defer=True)
    pool = np.frombuffer(bytes.fromhex(initial['final']),np.uint8).reshape(16,12)
    acquired = clock()
    extra = []
    loss = pool[:,0].astype(int)
    if initial['n']:
        rng = random.Random(key+600000000)

        def answer(q,j):
            return m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)

        extra = ask(pool,answer)
        loss = update(pool,extra)
    ready = clock()
    if name=='direct':
        bank = b''
        table = pool[loss.argmin(),1:].tobytes()
    else:
        bank,table = compile_bank(native,name,key,pool,loss)
    built = clock()
    assert len(table)==11 and max(table[:10])<5 and 0<table[-1]<31
    assert any(row[1:].tobytes()==table for row in pool)
    end = clock()
    evidence = dict(trace=initial['trace'],final=initial['final'],reason=initial['reason'],
                    extra=extra,loss=loss.tolist())
    return evidence,dict(bank=bank.hex(),table=table.hex(),total_ns=end-start,
                         ns=[acquired-start,ready-acquired,built-ready,end-built])


def main(root,path,grouped):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261','r262','r263'):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    for name in ('r265','r267','r269','r270'):
        with open('results/'+name+'/screen.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    tick = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-tick
    tick = clock()
    native = compiler(grouped)
    load = clock()-tick
    with (root/'runs.jsonl').open('x') as out:
        for seed in range(27301,27304):
            stream = five_targets(seed,seen)
            for i in range(512):
                key = seed*10000+i
                gold = next(stream)
                target = bytes((*gold[0],gold[1]))
                j = (i+seed)%3
                rec = dict(key=key,gold=gold,order=ARMS[j:]+ARMS[:j])
                for arm in rec['order']:
                    evidence,rec[arm] = build(lib,native,key,gold,arm)
                    assert rec.setdefault('evidence',evidence)==evidence
                for arm in rec['order']:
                    table = bytes.fromhex(rec[arm]['table'])
                    rec[arm].update(hits=count(table,target,70),exact=table==target)
                print(json.dumps(rec),file=out,flush=True)
                assert time.process_time()<480
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,grouped_load_ns=load,cpu_s=time.process_time(),
                rss_kib=resource.getrusage(0).ru_maxrss,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
