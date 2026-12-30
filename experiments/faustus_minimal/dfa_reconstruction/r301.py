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


def certified(loss,remaining,mode):
    i = int(loss.argmin())
    limit = loss[i]+remaining
    if np.any(loss[:i]<=limit):
        return False
    later = loss[i+1:]
    return bool(np.all(later>=limit) if mode=='T' else np.all(later>limit))


def run(lib,key,gold,mode):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    body,n,_ = build(lib,'C',trace,None,None)
    loss = (np.arange(len(body))>=n).astype(int)
    built = clock()
    extra = []
    for j in range(8):
        if mode!='F' and certified(loss,8-j,mode):
            break
        if not j:
            votes = predictions(body)
            available = sorted(set(range(511))-set(qs))
            random.Random(key+610000000).shuffle(available)
            noise = random.Random(key+620000000)
        delta = loss-loss.min()
        weight = 19*(delta==0)+(delta==1)
        margin = abs(2*(weight@votes)-weight.sum())
        q = available.pop(int(margin[available].argmin()))
        y = m.accepts(*gold,m.WORDS[q])^int(noise.random()<.05)
        loss += votes[:,q]!=y
        extra.append([q,y])
    table = bytes(body[loss.argmin()])
    assert len(table)==11 and max(table[:10])<5 and 0<table[10]<31
    elapsed = clock()-start
    return dict(mode=mode,elapsed=elapsed,initial=built-start,extra=extra,table=table.hex()),trace,body


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = clock()
    lib = ct.CDLL(path)
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    assert lib.build223(1)==84723248
    meta = dict(setup_ns=clock()-start,affinity=cpu,cpu=m.cpu_model_name(),python=sys.version,
                numpy=np.__version__,compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    with open('results/r300/tasks.jsonl') as src,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,src)):
            seq = random.Random(r['key']).sample('FST',3)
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
