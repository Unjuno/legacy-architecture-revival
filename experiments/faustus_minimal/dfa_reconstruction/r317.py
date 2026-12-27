"""Route a fixed number of wider banks before asking any extra questions."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r313 import EXTRA, exclusions, five_targets, other
from r316 import acquire, clock, m, panel, predictions, words


def prepare(lib,key,gold):
    start = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    noise = random.Random(key+620000000)
    flips = [int(noise.random()<.05) for _ in range(8)]
    obs = clock()
    pool = np.empty((1024,12),np.uint8)
    x = np.array(trace,np.int32)
    stats = np.zeros(6,np.int32)
    assert lib.decode314(3,0,x.ctypes.data,pool.ctypes.data,stats.ctypes.data)==1024
    n,w = [int(sum(pool[:,0]<=int(pool[0,0])+k)) for k in (1,2)]
    return dict(key=key,gold=gold,trace=trace,n=n,w=w,observe=obs-start,
                scan=clock()-obs,arms={}),pool[:w],flips


def disagreement(bank,trace):
    weights = np.where(bank[:,0]==bank[0,0],19,1)
    yes = weights@predictions(bank[:,1:])
    total = int(weights.sum())
    minority = np.minimum(yes,total-yes)
    minority[[q for q,y in trace]] = 0
    return int(minority.sum())/total


def route(a,inputs,key):
    tick = clock()
    eligible = [j for j,(bank,n,trace) in enumerate(inputs) if len(bank)>n]
    k = min(8,len(eligible))
    scores = {}
    if a in 'HL':
        scores = {j:disagreement(inputs[j][0][:inputs[j][1]],inputs[j][2]) for j in eligible}
        wide = sorted(eligible,key=scores.get,reverse=a=='H')[:k]
    elif a=='R':
        wide = random.Random(key+317000000).sample(eligible,k)
    else:
        wide = eligible if a=='W' else []
    return dict(wide=wide,scores=scores,ns=clock()-tick)


def batch(lib,stream,key,router=route,increment=None):
    group = [prepare(lib,key+j,next(stream)) for j in range(32)]
    inputs = [(bank,r['n'],r['trace']) for r,bank,_ in group]
    routes = {a:router(a,inputs,key) for a in random.Random(key).sample('HRLNW',5)}
    for j,(r,bank,flips) in enumerate(group):
        gold = r['gold']
        test = words(r['key'],900000000)
        truth = bytes(m.accepts(*gold,x) for x in test)
        def answer(q,i):
            return m.accepts(*gold,m.WORDS[q])^flips[i]
        for a in random.Random(r['key']+1).sample('HRLNW',5):
            tick = clock()
            size = r["n"]
            if j in routes[a]["wide"]:
                size = r["w"] if increment is None else size+increment
            assert size<=r["w"]
            policy = acquire(bank[:size],r['trace'],r['key'],answer)
            raw = bytes(bank[policy['steps'][-1][-1],1:])
            assert len(raw)==11 and max(raw[:10])<5 and 0<raw[-1]<31
            model = raw[:10],raw[10]
            built = clock()
            labels = bytes(m.accepts(*model,x) for x in test)
            end = clock()
            r['arms'][a] = dict(size=size,steps=policy['steps'],model=raw.hex(),
                active=built-tick,execute=end-built,labels=labels.hex(),
                correct=sum(x==y for x,y in zip(labels,truth)),exact=bool(m.equivalent(model,gold)))
        r['bank'] = bank.tobytes().hex()
    return dict(routes=routes,tasks=[r for r,_,_ in group])


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),excluded=len(seen),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode314.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with (root/'batches.jsonl').open('x') as dst:
        for block in range(31701,31704):
            stream = five_targets(block,seen)
            for i in range(12):
                print(json.dumps(batch(lib,stream,block*1000+32*i)),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
