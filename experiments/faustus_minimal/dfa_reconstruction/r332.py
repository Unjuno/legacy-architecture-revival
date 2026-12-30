"""Matched noisy observations with multiple beam widths."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r317 import EXTRA,clock,exclusions,five_targets,m,panel,prepare,words,predictions
from r326 import supply,tier
from r329 import beam
from r330 import evidence


def task(lib,key,gold):
    trace,_,elapsed = supply(None,key,gold,False)
    row = dict(key=key,gold=gold,trace=trace,supply=elapsed)
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    for a in random.Random(key).sample(['I','32','128','512'],4):
        start = clock()
        if a=='I':
            bank = tier(lib,trace[:36])
            q,y = np.array(trace[36:]).T
            loss = bank[:,0]+(predictions(bank[:,1:])[:,q]!=y).sum(1)
            raw = bytes(bank[loss.argmin(),1:])
            counts = []
        else:
            raw,hist,counts = beam(key,trace,None,'C',evidence,width=int(a))
            bank = hist[-1]
        assert len(raw)==11 and max(raw[:10])<5 and raw[10]<32
        model = raw[:10],raw[10]
        built = clock()
        labels = bytes(m.accepts(*model,w) for w in test)
        elapsed = clock()-built
        row[a] = dict(build=built-start,execute=elapsed,model=raw.hex(),
                      counts=counts,bank=bank.tobytes().hex(),labels=labels.hex(),
                      exact=bool(m.equivalent(model,gold)),
                      correct=sum(x==y for x,y in zip(labels,truth)))
    return row


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks','r320/tasks','r321/tasks','r322/tasks','r324/tasks'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    with open("results/r317/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
    with open("results/r318/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
    for seed in range(32701,32704):
        with np.load(f'results/r327_retry/{seed}.npz') as data:
            seen.update(map(tuple,data['edges']))
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),excluded=len(seen),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode323.argtypes = [ct.c_int]+[ct.c_void_p]*3
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with (root/'tasks.jsonl').open('x') as dst:
        for seed in range(33201,33204):
            stream = five_targets(seed,seen)
            for i in range(128):
                row = task(lib,seed*10000+i,next(stream))
                print(json.dumps(row),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
