"""Full-bank replay of calibrated retrieval questions, flips and products."""
import ctypes as ct
import gzip
import json
import math
from multiprocessing import Pool
from pathlib import Path
import random
import sys
import numpy as np
from test_r350 import votes,run,equivalent


def verify(args):
    r,weights = args
    key = r['key']
    t,b = r['gold']
    gold = t+[b]
    length = np.array([(q+1).bit_length()-1 for q in range(511)])
    factors = np.array([round(1e6*math.tanh(w/2000)**2) for w in weights],np.int64)[length]
    rng = random.Random(key+961000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    truth = bytes(run(gold,x) for x in test)
    order = list(range(511))
    random.Random(key+610000000).shuffle(order)
    order = np.array(order)
    for a in 'CAL':
        bank = np.frombuffer(bytes.fromhex(r['Cbank']['pool']),np.uint8).reshape(1024,12)
        assert list(map(bytes,bank))==sorted(set(map(bytes,bank)))
        v = votes(bank[:,1:])
        rec = r[a]
        assert len(rec['trace'])==48 and rec['trace'][:36]==r['C']['trace'][:36]
        rng = random.Random(key)
        used = np.zeros(511,int)
        loss = np.zeros(1024,int)
        cost = np.zeros(1024,int)
        materialized = set()
        for i,(q,y) in enumerate(rec['trace']):
            x = bin(q+1)[3:].translate(str.maketrans('01','ab'))
            z = run(gold,x)^int(rng.random()<(.09 if len(x)>6 else .01))
            assert y==z
            if i==36:
                assert np.array_equal(loss,bank[:,0])
            if i>=36:
                gap = loss-loss.min()
                close = np.flatnonzero(gap<=1)
                mass = np.where(gap[close]==0,19,1)
                if a in 'AL':
                    all_mass = np.rint(1024*np.exp((cost.min()-cost)/1000)).astype(np.int64)
                    close = np.flatnonzero(all_mass)
                    mass = all_mass[close]
                    materialized.update(close)
                yes = v[:,close]@mass
                score = yes*(mass.sum()-yes)*factors
                permitted = order[used[order]==0]
                best = permitted[score[permitted]==score[permitted].max()]
                assert q==best[used[best].argmin()]
            else:
                assert not used[q]
            used[q] += 1
            loss += v[q]!=y
            cost += weights[len(x)]*(v[q]!=y)
        raw = bytes(bank[cost.argmin(),1:])
        assert raw.hex()==rec['model'] and equivalent(raw,gold)==rec['exact']
        labels = bytes(run(raw,x) for x in test)
        assert labels.hex()==rec['labels'] and rec['correct']==sum(x==y for x,y in zip(labels,truth))
    assert len(materialized)==r['materialized']
    assert all(r['A'][k]==r['L'][k] for k in ('trace','model','labels','exact','correct'))
    return tuple(t)


def tasks(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            key = r['key']
            assert key==(36101+i//256)*10000+i%256
            if i%16==0:
                counts = (np.random.default_rng(key+361000000).random((64,9))<[.01]*7+[.09]*2).sum(0)
                weights = [round(1000*math.log((65-n)/(n+1))) for n in counts]
                assert weights==r['fit']['weights']
            yield r,weights


if __name__=='__main__':
    lib = ct.CDLL(sys.argv[2])
    lib.init359()
    lib.check359.argtypes = [ct.c_void_p]*3
    for i,(r,w) in enumerate(tasks(Path(sys.argv[1]))):
        if i%256:
            continue
        x = np.array(r['C']['trace'][:36],np.int32)
        for a in 'C':
            bank = np.frombuffer(bytes.fromhex(r['Cbank']['pool']),np.uint8)
            u = np.array([1 if a=='C' else min(3,max(1,round(w[len(bin(q+1))-3]/1000)))
                          for q,y in r[a]['trace'][:36]],np.int32)
            assert lib.check359(x.ctypes.data,u.ctypes.data,bank.ctypes.data)==1
    with Pool(3) as pool:
        graphs = list(pool.imap(verify,tasks(Path(sys.argv[1]))))
    assert len(graphs)==len(set(graphs))==768
    print('Verified 3 scalar banks, 48 calibrations, 27648 adaptive selections, 2304 products and 294912 labels')
