"""Nested prefixes with separate online credit ledgers."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
import numpy as np
from r322 import clock,m,panel,resolve,select,words
from r313 import other


def scan(lib,trace):
    x = np.array(trace,np.int32)
    pool = np.empty((1024,12),np.uint8)
    stats = np.zeros(6,np.int32)
    assert lib.decode323(len(trace),x.ctypes.data,pool.ctypes.data,stats.ctypes.data)==1024
    return pool


def trial(lib,key,gold,n,credit,test):
    tick = clock()
    rng = random.Random(key)
    qs = panel+random.Random(key+1000000).sample(other,16)[:n-24]
    trace = [[q,m.accepts(*gold,m.WORDS[q])^int(rng.random()<.05)] for q in qs]
    noise = random.Random(key+620000000)
    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^int(noise.random()<.05)
    observed = clock()
    pool = scan(lib,trace)
    bank = pool[pool[:,0]<=int(pool[0,0])+1]
    ready = clock()
    rec,loss,votes = select(bank,trace,key,answer,True)
    credit += 8-len(rec['steps'])
    tied = bool(sum(loss==loss.min())>1)
    idx,extra = rec['index'],[]
    if tied and credit:
        idx,extra,_ = resolve('T',key,loss,votes,answer)
        credit -= 1
    raw = bytes(bank[idx,1:])
    assert len(raw)==11 and max(raw[:10])<5 and 0<raw[10]<31
    model = raw[:10],raw[10]
    built = clock()
    labels = bytes(m.accepts(*model,x) for x in test)
    end = clock()
    target = list(gold[0])+[gold[1]]
    return dict(observe=observed-tick,scan=ready-observed,active=built-ready,
                execute=end-built,steps=rec['steps'],extra=extra,tied=tied,
                credit=credit,bank=bank.tobytes().hex(),size=len(bank),
                covered=bool((bank[:,1:]==target).all(1).any()),
                shortlisted=bool((pool[:,1:]==target).all(1).any()),
                model=raw.hex(),labels=labels.hex(),exact=bool(m.equivalent(model,gold))),pool,trace


def main(root,so):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),revision=subprocess.getoutput('git rev-parse HEAD'))
    tick = clock()
    lib = ct.CDLL(so)
    lib.build314.argtypes = [ct.c_void_p]
    lib.build314.restype = ct.c_size_t
    lib.decode323.argtypes = [ct.c_int]+[ct.c_void_p]*3
    fixed = np.array(panel,np.int32)
    assert lib.build314(fixed.ctypes.data)==24276524
    meta['setup'] = clock()-tick
    with open('results/r322/tasks.jsonl') as src,(root/'tasks.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,src)):
            if i%1024==0:
                credit = dict.fromkeys((32,36,40),0)
            key,gold = r['key'],r['gold']
            test = words(key,900000000)
            truth = bytes(m.accepts(*gold,x) for x in test)
            row = dict(key=key)
            checks = []
            for n in random.Random(key).sample([32,36,40],3):
                rec,pool,trace = trial(lib,key,gold,n,credit[n],test)
                assert trace==r['trace'][:n]
                rec['correct'] = sum(x==y for x,y in zip(bytes.fromhex(rec['labels']),truth))
                credit[n] = rec['credit']
                row[n] = rec
                if n==40:
                    assert rec['bank']==r['bank'] and rec['steps']==r['C']['steps']
                    assert all(rec[k]==r['arms']['T'][k] for k in ('model','labels','extra','exact','correct'))
                else:
                    checks.append((pool,trace,(40-n)//2))
            for pool,trace,k in checks:
                reference = scan(lib,trace+[[0,0],[0,1]]*k)
                reference[:,0] -= k
                assert np.array_equal(reference,pool)
            print(json.dumps(row),file=dst,flush=True)
            assert time.process_time()<600
    meta['cpu_s'] = time.process_time()
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
