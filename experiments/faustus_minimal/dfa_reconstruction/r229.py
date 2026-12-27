"""Refresh a fixed active trace, with or without safe skipping."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
import time
import resource

import numpy as np
from r228 import library, scan, m

clock = time.perf_counter_ns
source = Path('results/r228/runs.jsonl')


def choose(lib,gate,trace,cutoff,best,incumbent):
    start = clock()
    body = None
    winner = incumbent
    if not gate or best>cutoff:
        t = np.array(trace,np.int32)
        assert t.shape==(56,2)
        body = np.empty((1024,12),np.uint8)
        work = np.zeros(6,np.int32)
        assert lib.refresh229(t.ctypes.data,body.ctypes.data,work.ctypes.data)==1024
        if body[0,0]<best:
            winner = body[0,1:]
    raw = winner.tobytes()
    return clock()-start,raw,body


def study(root,path):
    root.mkdir()
    start = clock()
    lib = library(path)
    lib.refresh229.argtypes = [ct.c_void_p]*3
    setup = clock()-start
    with (root/'runs.jsonl').open('x') as fh:
        for r in map(json.loads,source.open()):
            key = r['key']
            gold = bytes(r['gold'][0]+[r['gold'][1]])
            pool = scan(lib,r['trace'])
            trace = r['trace']+r['L']['extra']
            loss = pool[:,0].astype(int)
            for q,y in r['L']['extra']:
                h = np.zeros(1024,int)
                for ch in m.WORDS[q]:
                    h = pool[np.arange(1024),1+2*h+(ch=='b')]
                loss += ((pool[:,11]>>h)&1)!=y
            k = int(loss.argmin())
            assert k==r['L']['k'] and pool[k,1:].tolist()==r['L']['model']
            cutoff,best = int(pool[-1,0]),int(loss[k])
            args = trace,cutoff,best,pool[k,1:]
            if key%1000==0:
                for gate in (True,False):
                    choose(lib,gate,*args)
            rng = random.Random(key)
            rounds = []
            for _ in range(3):
                times,models = {},{}
                for a in rng.sample('FG',2):
                    times[a],models[a],body = choose(lib,a=='G',*args)
                    if a=='F':
                        fresh = body
                assert models['F']==models['G']
                rounds.append(times)
            def rank(p):
                hits = np.flatnonzero((p[:,1:]==np.frombuffer(gold,np.uint8)).all(1))
                return int(hits[0]) if hits.size else -1
            rec = dict(key=key,rounds=rounds,cutoff=cutoff,best=best,first=fresh[0].tolist(),
                       model=list(models['F']),before=rank(pool),after=rank(fresh),
                       strict=models['F']==gold,naive=fresh[0,1:].tobytes()==gold)
            print(json.dumps(rec),file=fh)
            assert time.process_time()<360
    meta = dict(setup_ns=setup,cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    study(Path(sys.argv[1]),sys.argv[2])
