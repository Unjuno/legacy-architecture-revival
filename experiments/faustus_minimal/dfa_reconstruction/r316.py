"""Cross loss-tier subsets and acquisition, retaining a shared ordered bank."""
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

import numpy as np
from r296 import predictions
from r298 import clock,m,panel,words


def acquire(bank,trace,key,answer,retain=False):
    tick = clock()
    loss = bank[:,0].astype(int)
    votes = predictions(bank[:,1:])
    available = sorted(set(range(511))-{q for q,y in trace})
    random.Random(key+610000000).shuffle(available)
    steps = []
    for j in range(8):
        gap = loss-loss.min()
        weight = 19*(gap==0)+(gap==1)
        margin = abs(2*(weight@votes)-weight.sum())
        q = available.pop(int(margin[available].argmin()))
        y = answer(q,j)
        loss += votes[:,q]!=y
        steps.append([q,y,int(loss.argmin())])
    result = dict(steps=steps,ns=clock()-tick)
    return (result,loss,votes) if retain else result


def task(lib,r):
    key,trace,gold = r['key'],r['trace'],r['gold']
    pool = np.empty((1024,12),np.uint8)
    x = np.array(trace,np.int32)
    stats = np.zeros(6,np.int32)
    assert lib.decode314(3,0,x.ctypes.data,pool.ctypes.data,stats.ctypes.data)==1024
    sizes = {a:int(np.sum(pool[:,0]<=int(pool[0,0])+k)) for a,k in [('N',1),('W',2)]}
    noise = random.Random(key+620000000)
    flips = [int(noise.random()<.05) for _ in range(8)]
    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^flips[j]
    policies = {a:acquire(pool[:sizes[a]],trace,key,answer) for a in random.Random(key).sample('NW',2)}
    assert policies['N']['steps']==r['steps']
    test = words(key,900000000)
    truth = bytes(m.accepts(*gold,x) for x in test)
    target = list(gold[0])+[gold[1]]
    matches = np.flatnonzero((pool[:,1:]==target).all(1))
    pos = int(matches[0]) if len(matches) else 1024
    bank = pool[:sizes['W']]
    votes = predictions(bank[:,1:])
    results = {}
    for source,policy in policies.items():
        loss = bank[:,0].astype(int)
        for q,y,_ in policy['steps']:
            loss += votes[:,q]!=y
        for a,n in sizes.items():
            idx = int(loss[:n].argmin())
            t = bytes(bank[idx,1:])
            model = t[:10],t[10]
            labels = bytes(m.accepts(*model,x) for x in test)
            exact = bool(m.equivalent(model,gold))
            assert exact==(idx==pos)
            if a==source:
                assert idx==policy['steps'][-1][-1]
            reason = ('cap' if pos==1024 else 'tier' if pos>=n else 'exact' if exact
                      else 'tie' if loss[pos]==loss[idx] else 'beaten')
            results[a+source] = dict(index=idx,reason=reason,correct=sum(x==y for x,y in zip(labels,truth)))
    return dict(key=key,sizes=sizes,policies=policies,results=results,position=pos,
                digest=hashlib.sha256(pool).hexdigest(),bank=bank.tobytes().hex())


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode314.argtypes = [ct.c_int]*2+[ct.c_void_p]*3
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    with open('results/r315/tasks.jsonl') as src,(root/'tasks.jsonl').open('x') as dst:
        for r in map(json.loads,src):
            print(json.dumps(task(lib,r)),file=dst)
            assert time.process_time()<300
    meta = dict(cpu=m.cpu_model_name(),python=sys.version,affinity=cpu,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),revision=subprocess.getoutput('git rev-parse HEAD'),
                cpu_s=time.process_time())
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
