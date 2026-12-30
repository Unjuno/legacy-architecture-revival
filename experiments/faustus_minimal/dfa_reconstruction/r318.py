"""Equal expansion counts and rows using pre-query likelihood counts."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r317 import EXTRA, batch, clock, exclusions, five_targets, m, panel


def route(a,inputs,key):
    tick = clock()
    eligible = [j for j,(bank,n,_) in enumerate(inputs) if len(bank)>=n+64]
    k = min(8,len(eligible))
    scores = {}
    if a in 'HL':
        for j in eligible:
            bank,n,_ = inputs[j]
            best = int(np.count_nonzero(bank[:n,0]==bank[0,0]))
            scores[j] = 361*best+19*(n-best)
        wide = sorted(eligible,key=scores.get,reverse=a=='L')[:k]
    elif a=='R':
        wide = random.Random(key+318000000).sample(eligible,k)
    else:
        wide = eligible if a=='W' else []
    return dict(wide=wide,scores=scores,ns=clock()-tick)


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    with open("results/r317/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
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
        for block in range(31801,31804):
            stream = five_targets(block,seen)
            for i in range(12):
                print(json.dumps(batch(lib,stream,block*1000+32*i,route,64)),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
