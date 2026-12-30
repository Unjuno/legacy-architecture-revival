"""Independent query checks and scalar catalogue audit of sampled search results."""
import ctypes as ct
import gzip
import json
import math
from pathlib import Path
import random
import sys
import numpy as np
from scipy.special import expit
from test_r310 import run,equivalent


def check(root,so,cycle=368, matched=False, *, replay_arms=None):
    arms = "APHFN" if cycle==368 else "APHFNUV"
    if cycle==379:
        arms = "MCTL"
    if cycle==378:
        arms = "MNJST"
    if cycle==377:
        arms = "MBNH"
    if cycle==376:
        arms = "AM"
    if cycle==371:
        arms = "ABF"
    if cycle==374:
        arms = "AFBGRM"
    if cycle==373:
        arms = "AGF"
    if cycle==372:
        arms = "ADF"
    if matched:
        arms = "ARM"
        with gzip.open("results/r369/tasks.jsonl.gz","rt") as f:
            source = list(map(json.loads,f))
    if replay_arms is not None:
        arms = replay_arms
    lib = ct.CDLL(so)
    lib.init367()
    lib.check367.argtypes = [ct.c_void_p]*3
    train = set()
    for seed in range(32701,32704):
        with np.load(f'results/r327_retry/{seed}.npz') as f:
            train.update(map(tuple,f['edges']))
    if cycle==369:
        with gzip.open('results/r368/tasks.jsonl.gz','rt') as f:
            train.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    seen = set()
    words = [bin(k+1)[3:].translate(str.maketrans('01','ab')) for k in range(511)]
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            if matched:
                assert all(r[k]==source[i][k] for k in ("gold","w","A","key"))
            if i%128==0 and (cycle<371 or cycle in (377,378)):
                with np.load(f'results/r339/{33901+i//128}.npz') as net:
                    w,v,b,c = net.values()
            t,mask = r['gold']
            assert tuple(t) not in train and tuple(t) not in seen
            seen.add(tuple(t))
            gold = t+[mask]
            key = r['key']
            assert key==(cycle*100+1+i//128)*10000+i%128
            if i%16==0:
                counts = (np.random.default_rng(key+cycle*1000000).random((64,9))<[.01]*7+[.09]*2).sum(0)
                weights = np.rint(1000*np.log((65-counts)/(counts+1))).astype(int).tolist()
            assert r['w']==weights
            factor = [round(1e6*math.tanh(weights[len(x)]/2000)**2) for x in words]
            rng = random.Random(key+(cycle+600)*1000000)
            test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
            truth = bytes(run(gold,x) for x in test)
            for a in arms:
                rec = r[a]
                trace = rec['trace']
                assert trace[:36]==r[arms[0]]['trace'][:36] and len(trace)==48
                order = list(range(511))
                random.Random(key+610000000).shuffle(order)
                noise = random.Random(key)
                x = np.zeros(511,np.float32)
                for j,(q,y) in enumerate(trace):
                    if j>=36 and ((a!='A' and cycle<371) or (cycle in (377,378) and a in 'NH')):
                        if matched:
                            size = len(words[r["A"]["trace"][j][0]])
                            allowed = [k for k in order if len(words[k])==size]
                            if a=="M":
                                p = expit(np.maximum(x@w+b,0)@v+c).astype(float)
                                scores = p*(1-p)
                                assert q==max(allowed,key=scores.__getitem__)
                            else:
                                assert q==allowed[0]
                        elif a=='P':
                            assert q==order[0]
                        elif a=='H':
                            assert q==min(order,key=lambda k:len(words[k]))
                        else:
                            if j==36 or (a in 'NV' and (cycle<377 or j==42)):
                                p = expit(np.maximum(x@w+b,0)@v+c).astype(float)
                                scores = p*(1-p)*(1 if a in 'UV' else factor)
                            assert q==max(order,key=scores.__getitem__)
                    order.remove(q)
                    assert y==run(gold,words[q])^int(noise.random()<(.09 if len(words[q])>6 else .01))
                    x[q] = 2*y-1
                model = bytes.fromhex(rec['model'])
                assert rec['cost']==sum(weights[len(words[q])] for q,y in trace if run(model,words[q])!=y)
                if i%16==0:
                    u = np.array(trace,np.int32)
                    costs = np.array([weights[len(words[q])] for q,y in trace],np.int32)
                    dest = np.empty(11,np.uint8)
                    assert rec['cost']==lib.check367(u.ctypes.data,costs.ctypes.data,dest.ctypes.data)
                    assert model==dest.tobytes()
                labels = bytes(run(model,x) for x in test)
                assert rec['exact']==equivalent(model,gold) and labels.hex()==rec['labels']
                assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
    assert len(seen)==384
    print(f'Verified {24*len(arms)} global optima, {384*len(arms)} product checks and {49152*len(arms)} labels')


if __name__=='__main__':
    check(Path(sys.argv[1]),sys.argv[2])
