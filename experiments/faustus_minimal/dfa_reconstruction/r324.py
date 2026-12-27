"""Fixed budget acquisition with and without early bank truncation."""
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
from r323 import scan,other
from r321 import weighted


def trial(lib,key,gold,test,a,selector=None):
    start = clock()
    n = 40 if a=='B' else 36
    # Reserve the same random tail for B and R only.
    qs = panel+random.Random(key+1000000).sample(other,16)
    rng = random.Random(key)
    def ask(q):
        return m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)
    trace = [[q,ask(q)] for q in qs[:n]]
    obs = clock()
    pool = scan(lib,trace)
    bank = pool[pool[:,0]<=int(pool[0,0])+1]
    ready = clock()
    if selector is not None:
        raw = selector(lib,key,bank,trace,ask)
    else:
        loss = bank[:,0].astype(int)
        votes = predictions(bank[:,1:])
        available = list(range(511))
        random.Random(key+610000000).shuffle(available)
        for q,y in trace:
            available.remove(q)
        for i in range(n,48):
            q = qs[i] if a=='R' and i<40 else weighted(loss,votes,available)
            available.remove(q)
            y = ask(q)
            trace.append([q,y])
            loss += votes[:,q]!=y
        raw = bytes(bank[loss.argmin(),1:])
    assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
    model = raw[:10],raw[10]
    built = clock()
    labels = bytes(m.accepts(*model,x) for x in test)
    end = clock()
    target = list(gold[0])+[gold[1]]
    return dict(trace=trace,observe=obs-start,scan=ready-obs,active=built-ready,
                execute=end-built,bank=bank.tobytes().hex(),size=len(bank),
                covered=bool((bank[:,1:]==target).all(1).any()),
                model=raw.hex(),labels=labels.hex(),exact=bool(m.equivalent(model,gold)))


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks','r320/tasks','r321/tasks','r322/tasks'):
        with open('results/'+path+'.jsonl') as f:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    with open("results/r317/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
    with open("results/r318/batches.jsonl") as src:
        for group in map(json.loads,src):
            seen.update(tuple(r["gold"][0]) for r in group["tasks"])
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
        for block in range(32401,32404):
            stream = five_targets(block,seen)
            for i in range(512):
                key = block*10000+i
                gold = next(stream)
                test = words(key,900000000)
                truth = bytes(m.accepts(*gold,x) for x in test)
                row = dict(key=key,gold=gold)
                for a in random.Random(key).sample('ARB',3):
                    rec = trial(lib,key,gold,test,a)
                    rec['correct'] = sum(x==y for x,y in zip(bytes.fromhex(rec['labels']),truth))
                    row[a] = rec
                print(json.dumps(row),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
