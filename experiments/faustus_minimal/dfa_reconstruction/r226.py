"""Passive inverse DFA comparison, run from repository root."""
import ctypes as ct
import hashlib
import json
import random
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.special import expit
from r181 import draw, encode, five_targets, m, propose

clock = time.perf_counter_ns
base = Path('results/r181')


def prepare(root, so):
    root.mkdir()
    with np.load(base/'train.npz') as data:
        seen = set(map(tuple,data['y'][:,:50].reshape(-1,10,5).argmax(2)))
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,open('results/r222/tasks.jsonl')))
    for seed in range(22601,22604):
        targets = five_targets(seed,seen)
        order = random.Random(seed).sample('BVDGU',5)
        tasks = [next(targets) for _ in range(128)]
        (root/f'{seed}.json').write_text(json.dumps(dict(tasks=tasks,order=order)))
        for arm in order:
            print(seed,arm,flush=True)
            subprocess.run([sys.executable,__file__,root,so,str(seed),arm],check=True)


def run(root,so,seed,a):
    tasks = json.loads((root/f'{seed}.json').read_text())['tasks']
    panel = json.load(open('results/r152/panels.json'))['panel']
    other = sorted(set(range(511))-set(panel))
    start = clock()
    size = 0
    if a in 'BV':
        lib = ct.CDLL(so)
        lib.build223.restype = ct.c_size_t
        lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
        size = lib.build223(1)
        assert size == 84723248
    elif a in 'DG':
        with np.load(base/f'{seed-4500}.npz') as z:
            w,v,b,c = (z[k] for k in z.files)
        size = sum(x.nbytes for x in (w,v,b,c))
    setup = clock()-start
    with (root/f'{seed}{a}.jsonl').open('x') as fh:
        for i,gold in enumerate(tasks):
            key = seed*1000+i
            rng = random.Random(key+400000000)
            words = [''.join(rng.choices('ab',k=68)) for _ in range(100)]
            log = {}
            start = clock()
            rng = random.Random(key)
            qs = panel+random.Random(key+1000000).sample(other,16)
            trace = [(q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)) for q in qs]
            acquired = clock()
            if a in 'BV':
                t = np.array(trace,np.int32)
                body = np.empty((1024,12),np.uint8)
                stats = np.zeros(6,np.int32)
                n = lib.decode225(3 if a=='V' else 0,0,t.ctypes.data,body.ctypes.data,stats.ctypes.data)
                assert n == 1024
                pool = body[:,1:]
            else:
                p = np.full(55,.5) if a=='U' else expit(np.maximum(encode(trace)@w+b,0)@v+c)
                if a=='D':
                    pool = draw(p,None)
                else:
                    pool,log = propose(p,trace,key,None,passive=True)
            constructed = clock()
            raw = pool[0].tobytes()
            assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
            model = raw[:10],raw[10]
            ready = clock()
            predictions = bytes(m.accepts(*model,x) for x in words)
            end = clock()
            target = bytes(gold[0]+[gold[1]])
            hits = np.flatnonzero((pool==np.frombuffer(target,np.uint8)).all(1))
            log.update(key=key,trace=trace,model=list(raw),count=len(pool),
                       digest=hashlib.sha256((body if a in 'BV' else pool).tobytes()).hexdigest(),
                       rank=int(hits[0]) if hits.size else -1,exact=m.equivalent(model,gold),
                       correct=sum(y==m.accepts(*gold,x) for x,y in zip(words,predictions)),
                       acquire_ns=acquired-start,build_ns=constructed-acquired,
                       validate_ns=ready-constructed,serve_ns=end-ready,total_ns=end-start)
            print(json.dumps(log),file=fh)
            assert time.process_time()<360
    meta = dict(setup_ns=setup,bytes=size,cpu=m.cpu_model_name(),python=sys.version,
                numpy=np.__version__,sklearn=m.sklearn.__version__,
                peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (root/f'{seed}{a}.meta').write_text(json.dumps(meta))


if __name__=='__main__':
    if len(sys.argv)==3:
        prepare(Path(sys.argv[1]),sys.argv[2])
    else:
        run(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]),sys.argv[4])
