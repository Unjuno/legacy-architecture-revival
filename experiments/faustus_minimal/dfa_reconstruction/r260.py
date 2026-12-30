"""Unfiltered, paired end-to-end DFA construction."""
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
from r240 import callback, excluded, five_targets, other, panel, query
from r257 import ask, clock, construct, count, library, m, order, scan, student, update


def audit(lib, obs, reference):
    expected = np.empty((2,16,12),np.uint8)
    ranks = np.empty(2,np.int32)
    check = np.empty((256,12),np.uint8)
    assert lib.audit257(obs.ctypes.data,reference,expected.ctypes.data,
                        ranks.ctypes.data,check.ctypes.data)==3705306
    return expected[0],check


def build(lib, key, gold, early, *, shortlist=False, selector=None, stop=None, defer=False):
    start = clock()
    rng = random.Random(key)
    noise = [int(rng.random()<.05) for _ in range(52)]

    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^noise[j]

    qs = panel+random.Random(key+1000000).sample(other,16)
    initial = [[q,answer(q,j)] for j,q in enumerate(qs)]
    pool = scan(lib,initial)
    if shortlist or selector is not None:
        original = pool.copy()
    loss,b = query(lib,'B',key,pool,lambda q,j:answer(q,40+j))
    pool[:,0] = loss
    loss,a = query(lib,'A',key,pool,lambda q,j:answer(q,44+j))
    middle = b['trace']+a['trace']
    prefix = initial+middle
    acquired = clock()
    if early:
        trace = np.array(prefix,np.int32)
        candidates = np.empty((256,12),np.uint8)
        assert lib.early259(trace.ctypes.data,candidates.ctypes.data)==256
    else:
        pool[:,0] = loss
        candidates = pool[loss.argsort(kind='stable')[:256]]
    refreshed = clock()
    if stop is not None:
        if selector is None or early:
            raise ValueError("stopping requires late selective ranking")
        stop = stop(int(original[-1,0]),int(candidates[-1,0]))
    last = ask(candidates,lambda q,j:answer(q,48+j),stop)

    obs = np.array(prefix+last,np.int32)
    asked = clock()
    if selector is not None:
        final = selector(original,pool,last)
        shortlist = final is not None
    if shortlist:
        fallback = False
        if selector is None:
            final = order(original,middle,last)[:16]
    else:
        assert len(last)==4
        full = np.empty_like(pool)
        assert lib.refresh256(obs.ctypes.data,full.ctypes.data)==1024
        fallback = bool(full[-1,0]<=full[15,0])
        if fallback:
            # Rank probe can be any valid table. Never pass the target here.
            final,_ = audit(lib,obs,full[0,1:].tobytes())
        else:
            full[:,0] = 0
            full[:,0] = update(full,initial)
            final = order(full,middle,last)[:16]
    ranked = clock()
    if defer:
        assert final.shape==(16,12) and np.all(final[:-1,0]<=final[1:,0])
        assert all(answer(q,j)==y for j,(q,y) in enumerate(prefix+last))
        levels = final[:,0]
        n = int(sum(levels<=int(levels[0])+12)) if levels[0]==levels[1] else 0
        end = clock()
        return dict(trace=obs.tolist(),final=final.tobytes().hex(),n=n,
                    ns=[acquired-start,refreshed-acquired,asked-refreshed,
                        ranked-asked,0,end-ranked],total_ns=end-start)
    _,_,bank,table,_,_,_ = construct(key,final,final[:,0].astype(int),16)
    built = clock()
    assert len(table)==11 and max(table[:10])<5 and 0<table[-1]<31
    assert any(bytes(row[1:])==table for row in final)
    assert all(answer(q,j)==y for j,(q,y) in enumerate(prefix+last))
    end = clock()
    stamps = [start,acquired,refreshed,asked,ranked,built,end]
    return dict(trace=obs.tolist(),pool=candidates.tobytes().hex(),fallback=fallback,
                final=final.tobytes().hex(),bank=bank.hex(),table=table.hex(),
                ns=[y-x for x,y in zip(stamps,stamps[1:])],total_ns=end-start)


def verify(lib,key,gold,row):
    tick = clock()
    obs = np.array(row['trace'],np.int32)
    target = bytes((*gold[0],gold[1]))
    assert obs.shape==(52,2)
    table = bytes.fromhex(row['table'])
    assert student(key,bytes.fromhex(row['bank']))==table
    if key%1000%16==0 or row['fallback']:
        expected,check = audit(lib,obs,target)
        assert expected.tobytes().hex()==row['final']
        if row['early']:
            assert check.tobytes().hex()==row['pool']
    row.update(exact=table==target,hits=count(table,target,70),audit_ns=clock()-tick)


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = excluded()
    for name in ('r240','r242','r249/tasks'):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    with (root/'runs.jsonl').open('x') as log:
        for seed in range(26001,26004):
            stream = five_targets(seed,seen)
            for i in range(64):
                key = seed*1000+i
                gold = next(stream)
                rec = dict(key=key,gold=gold)
                for early in (bool(i%2),not i%2):
                    rec['early' if early else 'late'] = dict(early=early,**build(lib,key,gold,early))
                assert rec['early']['trace'][:48]==rec['late']['trace'][:48]
                for name in ('early','late'):
                    verify(lib,key,gold,rec[name])
                print(json.dumps(rec),file=log,flush=True)
                assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,cpu_s=time.process_time(),rss_kib=resource.getrusage(0).ru_maxrss,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
