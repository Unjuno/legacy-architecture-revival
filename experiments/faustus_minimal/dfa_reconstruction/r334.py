"""One adaptive reply versus twelve on a common indexed tier."""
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
from r324 import trial
from r325 import native,Answer
from r333 import choose


def selector(arm):
    def select(lib,key,bank,trace,ask):
        unused = sorted(set(range(511))-{q for q,y in trace})
        qs = random.Random(key+326000000).sample(unused,12)
        for q in qs[:-1]:
            trace.append([q,ask(q)])
        votes = predictions(bank[:,1:])
        q,y = np.array(trace[36:]).T
        loss = bank[:,0]+(votes[:,q]!=y).sum(1)
        leaders = np.flatnonzero(loss==loss.min())
        q = qs[-1]
        if arm[0]=='T':
            q = choose(key,trace,bank[leaders,1:],q)
        y = ask(q)
        trace.append([q,y])
        loss += votes[:,q]!=y
        i = loss.argmin() if arm[1]=='A' else leaders[loss[leaders].argmin()]
        return bytes(bank[i,1:])
    return select


def task(lib,key,gold):
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,w) for w in test)
    row = dict(key=key,gold=gold)
    for a in random.Random(key).sample(['RF','RA','TF','TA','N'],5):
        rec = trial(lib,key,gold,test,'A',native if a=='N' else selector(a))
        bank = rec.pop('bank')
        assert row.setdefault('bank',bank)==bank
        rec['correct'] = sum(x==y for x,y in zip(bytes.fromhex(rec['labels']),truth))
        row[a] = rec
    return row


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks','r320/tasks','r321/tasks','r322/tasks','r324/tasks','r332/tasks'):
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
    lib.acquire325.argtypes = [ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,Answer]
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with (root/'tasks.jsonl').open('x') as dst:
        for seed in range(33401,33404):
            stream = five_targets(seed,seen)
            for i in range(512):
                row = task(lib,seed*10000+i,next(stream))
                print(json.dumps(row),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
