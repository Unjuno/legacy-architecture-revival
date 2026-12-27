"""Nested W prefixes on fresh targets, matched fixed and adaptive indexed arms."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r298 import build, clock, encode, exclusions, expit, five_targets, m, other, panel, query, words
from r310 import draw, search

EXTRA = ('r286/B/inputs','r291/tasks','r292/tasks','r293/tasks','r294/tasks',
         'r282_retry/runs','r285/inputs','r298/tasks','r300/tasks')


def task(key,gold,weights,lib):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    noise = random.Random(key+620000000)
    flips = [int(noise.random()<.05) for _ in range(8)]
    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^flips[j]
    observed = clock()
    extra = random.Random(key+610000000).sample(sorted(set(range(511))-set(qs)),8)
    fixed = [dict(q=q) for q in extra]
    sampled = clock()
    full = trace+[[q,answer(q,j)] for j,q in enumerate(extra)]
    replied = clock()
    arms = {}
    for a in random.Random(key).sample('WIA',3):
        tick = clock()
        if a=='W':
            w,v,b,c = weights
            p = expit(np.maximum(encode(full)@w+b,0)@v+c)
            u = np.random.default_rng(key+313000000).random((3,15))
            starts = [bytes(draw(p,None)[0,:10])]+[bytes(t[:10]) for t in draw(np.ones(55),u)]
            def snapshot(n,t,loss,count):
                if n in (8,16,32,64):
                    assert len(t)==11 and max(t[:10])<5 and t[-1]<32
                    arms[str(n)] = dict(model=t.hex(),loss=loss,distinct=count,
                                        build=clock()-tick+replied-observed)
            record,_ = search(starts,'W',full,64,checkpoint=snapshot)
        else:
            body,n,_ = build(lib,'C',trace,None,None)
            steps = query(body,n,trace,key,'F' if a=='I' else 'W',answer,fixed)['steps']
            t = bytes(body[steps[-1]['index']])
            assert len(t)==11 and max(t[:10])<5 and t[-1]<32
            arms[a] = dict(model=t.hex(),steps=steps,build=clock()-tick+(sampled-observed if a=='I' else 0))
    assert full[40:]==[[s['q'],s['y']] for s in arms['I']['steps']]
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    for a in random.Random(key+1).sample(list(arms),6):
        rec = arms[a]
        tick = clock()
        t = bytes.fromhex(rec['model'])
        model = t[:10],t[-1]
        labels = bytes(m.accepts(*model,x) for x in test)
        rec.update(execute=clock()-tick,labels=labels.hex(),exact=bool(m.equivalent(model,gold)),
                   correct=sum(x==y for x,y in zip(labels,truth)))
    return dict(key=key,gold=gold,trace=full,observe=observed-start,arms=arms,
                starts=[t.hex() for t in starts],path=record['path'])


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in EXTRA:
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta = dict(cpu=m.cpu_model_name(),python=sys.version,affinity=cpu,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),excluded=len(seen),
                revision=subprocess.getoutput('git rev-parse HEAD'),weights={})
    tick = clock()
    lib = ct.CDLL(so)
    lib.build223.restype = ct.c_size_t
    lib.decode225.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    assert lib.build223(1)==84723248
    meta['index'] = clock()-tick
    with (root/'tasks.jsonl').open('x') as dst:
        for block in range(31301,31304):
            tick = clock()
            with np.load(f'results/r181/{block-13200}.npz') as f:
                weights = tuple(f[f'arr_{j}'] for j in range(4))
            meta['weights'][block] = clock()-tick
            stream = five_targets(block,seen)
            for i in range(128):
                print(json.dumps(task(block*1000+i,next(stream),weights,lib)),file=dst)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
