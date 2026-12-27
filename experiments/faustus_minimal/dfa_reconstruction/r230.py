"""Cross question source and final pool on the R228 replay."""
import ctypes as ct
import json
from pathlib import Path
import random
import resource
import sys
import time

import numpy as np
from r228 import callback, library, m, scan, serve

clock = time.perf_counter_ns
source = Path('results/r228/runs.jsonl')


def setup(path):
    lib = library(path)
    lib.refresh230.argtypes = [ct.c_int]+[ct.c_void_p]*3
    lib.update230.argtypes = [ct.c_void_p]*2
    lib.extend189.argtypes = [ct.c_void_p,callback]+[ct.c_void_p]*3
    return lib


def prepare(lib,a,original,prefix,scalar=0):
    if a=='O':
        pool = original.copy()
        t = np.array(prefix[40:],np.int32)
        assert t.shape==(8,2)
        assert lib.update230(t.ctypes.data,pool.ctypes.data)==0
    else:
        pool = np.empty_like(original)
        work = np.zeros(6,np.int32)
        t = np.array(prefix,np.int32)
        assert t.shape==(48,2)
        assert lib.refresh230(scalar,t.ctypes.data,pool.ctypes.data,work.ctypes.data)==1024
    return pool


def suffix(lib,a,original,prefix,answer,words):
    start = clock()
    pool = prepare(lib,a,original,prefix)
    prepared = clock()
    trace = np.empty((8,2),np.int32)
    work = np.zeros(3,np.int32)
    loss = np.empty(1024,np.uint8)
    k = lib.extend189(pool.ctypes.data,callback(answer),trace.ctypes.data,
                      work.ctypes.data,loss.ctypes.data)
    assert 0<=k<1024
    selected = clock()
    pred = serve(pool[k,1:],words)
    end = clock()
    return pool,trace.tolist(),k,pred,[prepared-start,selected-prepared,end-selected,end-start]


def study(root,path):
    root.mkdir()
    start = clock()
    lib = setup(path)
    setup_ns = clock()-start
    with (root/'runs.jsonl').open('x') as fh:
        for r in map(json.loads,source.open()):
            key,gold = r['key'],r['gold']
            original = scan(lib,r['trace'])
            prefix = r['trace']+r['A']['extra']
            rng = random.Random(key)
            flips = [int(rng.random()<.05) for _ in range(56)]
            rng = random.Random(key+400000000)
            words = [''.join(rng.choices('ab',k=68)) for _ in range(100)]
            truth = [m.accepts(*gold,w) for w in words]

            def answer(q,j):
                return m.accepts(*gold,m.WORDS[q])^flips[48+j]

            args = original,prefix,answer,words
            if key%1000==0:
                for a in 'ON':
                    suffix(lib,a,*args)
            order = random.Random(key)
            rec = dict(key=key,rounds=[])
            pools = {}
            for _ in range(3):
                times = {}
                for a in order.sample('ON',2):
                    pools[a],trace,k,pred,times[a] = suffix(lib,a,*args)
                    assert rec.setdefault(a,trace)==trace
                    log = dict(model=pools[a][k,1:].tolist(),k=k,
                               correct=sum(x==y for x,y in zip(pred,truth)))
                    assert rec.setdefault(a+a,log)==log
                rec['rounds'].append(times)
            assert rec['O']==r['L']['extra'][8:] and rec['OO']['model']==r['L']['model']
            target = gold[0]+[gold[1]]
            for a,b in ('ON','NO'):
                pool = pools[b].copy()
                t = np.array(rec[a],np.int32)
                assert lib.update230(t.ctypes.data,pool.ctypes.data)==0
                k = int(pool[:,0].argmin())
                pred = serve(pool[k,1:],words)
                rec[a+b] = dict(model=pool[k,1:].tolist(),k=k,
                                correct=sum(x==y for x,y in zip(pred,truth)))
                rec[b+'_hit'] = bool((pool[:,1:]==target).all(1).any())
            for a in ('OO','ON','NO','NN'):
                row = rec[a]['model']
                rec[a]['exact'] = m.equivalent((row[:10],row[10]),gold)
            print(json.dumps(rec),file=fh)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),setup_ns=setup_ns,python=sys.version,numpy=np.__version__,
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),sys.argv[2])
