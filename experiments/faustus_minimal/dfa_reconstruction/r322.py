"""Online credits from certified early termination."""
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
from r320 import resolve
from r321 import weighted


def select(bank,trace,key,answer,stop):
    start = clock()
    loss = bank[:,0].astype(int)
    votes = predictions(bank[:,1:])
    available = sorted(set(range(511))-{q for q,_ in trace})
    random.Random(key+610000000).shuffle(available)
    steps = []
    for j in range(8):
        if stop and (len(loss)==1 or np.partition(loss,1)[1]-loss.min()>8-j):
            break
        q = weighted(loss,votes,available)
        available.remove(q)
        y = answer(q,j)
        loss += votes[:,q]!=y
        steps.append([q,y])
    idx = int(loss.argmin())
    return dict(steps=steps,index=idx,ns=clock()-start),loss,votes


def task(lib,key,gold,credit):
    r,pool,flips = prepare(lib,key,gold)
    bank = pool[:r['n']]
    def answer(q,j):
        if j==8:
            rng = random.Random(key+620000000)
            for _ in range(8):
                rng.random()
            return m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)
        return m.accepts(*gold,m.WORDS[q])^flips[j]
    for a in random.Random(key).sample('NC',2):
        rec,loss,votes = select(bank,r['trace'],key,answer,a=='C')
        r[a] = rec
        if a=='C':
            state = loss,votes
    start = clock()
    credit += 8-len(r['C']['steps'])
    tied = bool((state[0]==state[0].min()).sum()>1)
    spend = tied and credit>0
    credit -= int(spend)
    accounting = clock()-start
    assert credit>=0 and r['C']['index']==r['N']['index']
    r.update(credit=credit,tied=tied,accounting=accounting,bank=bank.tobytes().hex())
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    for a in random.Random(key+1).sample('NCTR',4):
        base = r['N' if a=='N' else 'C']
        idx,extra,cost = base['index'],[],0
        if a in 'TR' and spend:
            idx,extra,cost = resolve(a,key,*state,answer)
        start = clock()
        raw = bytes(bank[idx,1:])
        assert len(raw)==11 and max(raw[:10])<5 and 0<raw[-1]<31
        model = raw[:10],raw[10]
        labels = bytes(m.accepts(*model,x) for x in test)
        elapsed = clock()-start
        r['arms'][a] = dict(index=idx,extra=extra,resolve=cost,execute=elapsed,
                            model=raw.hex(),labels=labels.hex(),exact=bool(m.equivalent(model,gold)),
                            correct=sum(x==y for x,y in zip(labels,truth)))
    return r


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks','r315/tasks','r320/tasks','r321/tasks'):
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
    lib.decode314.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with (root/'tasks.jsonl').open('x') as dst:
        for block in range(32201,32204):
            stream = five_targets(block,seen)
            credit = 0
            for i in range(1024):
                row = task(lib,block*10000+i,next(stream),credit)
                credit = row['credit']
                print(json.dumps(row),file=dst,flush=True)
                assert time.process_time()<300
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
