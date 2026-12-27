"""Stop before asking any further questions once the winner is fixed."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r298 import build, clock, m, other, panel
from r296 import predictions


from r301 import certified


def bind(lib):
    fn = lib.score302
    fn.argtypes = [ct.c_int]*3+[ct.c_void_p]*4
    return fn


def run(lib,key,gold,mode):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    body,n,_ = build(lib,'C',trace,None,None)
    loss = (np.arange(len(body))>=n).astype(int)
    built = clock()
    extra = []
    work = []
    for j in range(8):
        if certified(loss,8-j,'T'):
            break
        if not j:
            votes = np.ascontiguousarray(predictions(body),dtype=np.uint8)
            available = sorted(set(range(511))-set(qs))
            random.Random(key+610000000).shuffle(available)
            noise = random.Random(key+620000000)
        delta = loss-loss.min()
        weight = 19*(delta==0)+(delta==1)
        if mode=='N':
            margin = abs(2*(weight@votes)-weight.sum())
            pos = int(margin[available].argmin())
            work.append([511,len(body)])
        else:
            order = np.asarray(available,np.int32)
            stats = np.zeros(2,np.int32)
            assert weight.dtype==np.int64
            pos = lib.score302(mode=='P',len(body),len(order),votes.ctypes.data,
                               weight.ctypes.data,order.ctypes.data,stats.ctypes.data)
            assert 0<=pos<len(order)
            work.append(stats.tolist())
        q = available.pop(pos)
        y = m.accepts(*gold,m.WORDS[q])^int(noise.random()<.05)
        loss += votes[:,q]!=y
        extra.append([q,y])
    table = bytes(body[loss.argmin()])
    assert len(table)==11 and max(table[:10])<5 and 0<table[10]<31
    elapsed = clock()-start
    return dict(mode=mode,work=work,elapsed=elapsed,initial=built-start,extra=extra,table=table.hex()),trace,body


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = clock()
    lib = ct.CDLL(path)
    bind(lib)
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    assert lib.build223(1)==84723248
    meta = dict(setup_ns=clock()-start,affinity=cpu,cpu=m.cpu_model_name(),python=sys.version,
                numpy=np.__version__,compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    with open('results/r300/tasks.jsonl') as src,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,src)):
            seq = random.Random(r['key']).sample('NDP',3)
            samples = []
            for j in range(3):
                for mode in seq[j:]+seq[:j]:
                    s,trace,body = run(lib,r['key'],r['gold'],mode)
                    assert trace==r['trace'] and body.tobytes().hex()==r['body']
                    samples.append(s)
            print(json.dumps(dict(key=r['key'],samples=samples)),file=dst)
            assert time.process_time()<360
        assert i==383
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
