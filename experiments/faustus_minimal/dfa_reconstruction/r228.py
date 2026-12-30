"""Native acquisition, identical initial observations and serving workload."""
import ctypes as ct
import json
from pathlib import Path
import random
import resource
import sys
import time

import numpy as np
from five_targets import five_targets
from r227 import m, panel, other, serve

clock = time.perf_counter_ns
callback = ct.CFUNCTYPE(ct.c_int,ct.c_int,ct.c_int)


def exclusions():
    with np.load('results/r181/train.npz') as data:
        seen = set(map(tuple,data['y'][:,:50].reshape(-1,10,5).argmax(2)))
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r222/tasks.jsonl')))
    for seed in range(22601,22604):
        seen.update(tuple(t) for t,_ in json.load(open(f'results/r226/{seed}.json'))['tasks'])
    return seen


def library(path):
    lib = ct.CDLL(path)
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    for fn in (lib.random228,lib.select196,lib.select186):
        fn.argtypes = [ct.c_int,ct.c_void_p,callback,ct.c_void_p,ct.c_void_p]
    assert lib.build223(1)==84723248
    return lib


def scan(lib,trace,mode=3):
    t = np.array(trace,np.int32)
    assert t.shape==(40,2)
    pool = np.empty((1024,12),np.uint8)
    stats = np.zeros(6,np.int32)
    n = lib.decode225(mode,0,t.ctypes.data,pool.ctypes.data,stats.ctypes.data)
    assert n==1024
    return pool


def run(lib,a,key,gold,words):
    start = clock()
    noise = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)

    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^int(noise.random()<.05)

    trace = [(q,answer(q,i)) for i,q in enumerate(qs)]
    acquired = clock()
    pool = scan(lib,trace)
    ranked = clock()
    k = 0
    if a!='S':
        extra = np.empty((16 if a=='L' else 8,2),np.int32)
        work = np.zeros(3,np.int32)
        if a=='R':
            rng = random.Random(key+2000000)
            extra[:,0] = [rng.randrange(511) for _ in range(8)]
        fn = {'A':lib.select196,'L':lib.select186,'R':lib.random228}[a]
        k = fn(1,pool.ctypes.data,callback(answer),extra.ctypes.data,work.ctypes.data)
        assert 0<=k<1024
    selected = clock()
    pred = serve(pool[k,1:],words)
    end = clock()
    times = [acquired-start,ranked-acquired,selected-ranked,end-selected,end-start]
    return times,pool,k,pred,trace,extra.tolist() if a!='S' else []


def study(root,path):
    root.mkdir()
    seen = exclusions()
    start = clock()
    lib = library(path)
    setup = clock()-start
    with (root/'runs.jsonl').open('x') as fh:
        for seed in range(22801,22804):
            targets = five_targets(seed,seen)
            for i in range(128):
                key = seed*1000+i
                gold = next(targets)
                rng = random.Random(key+400000000)
                words = [''.join(rng.choices('ab',k=68)) for _ in range(100)]
                truth = [m.accepts(*gold,w) for w in words]
                order = random.Random(key)
                rec = dict(key=key,gold=gold,rounds=[])
                arms = 'SRAL'
                if i==0:
                    for a in arms:
                        run(lib,a,key,gold,words)
                for j in range(3):
                    times = {}
                    for a in order.sample(arms,4):
                        times[a],pool,k,pred,trace,extra = run(lib,a,key,gold,words)
                        row = pool[k,1:].tolist()
                        log = dict(k=k,model=row,extra=extra,exact=m.equivalent((row[:10],row[10]),gold),
                                   correct=sum(x==y for x,y in zip(pred,truth)))
                        assert rec.setdefault(a,log)==log and rec.setdefault('trace',trace)==trace
                    rec['rounds'].append(times)
                print(json.dumps(rec),file=fh)
                assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),numpy=np.__version__,python=sys.version,setup_ns=setup,
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),sys.argv[2])
