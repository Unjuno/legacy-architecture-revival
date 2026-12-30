"""Frozen H replay. Cost ratio uses recorded D base from collection."""
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import random
import sys
from time import perf_counter_ns as clock
import numpy as np

root = Path(sys.argv[1])
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
fn = ct.CDLL(sys.argv[2]).select348
fn.argtypes = [ct.c_void_p]*4
meta = json.loads((root/'meta.json').read_text())
rows = []
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,row in enumerate(map(json.loads,f)):
        r = row['H']
        bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
        assert (bank[:,:1]<=36).all() and (bank[:,1:11]<5).all() and (bank[:,11]<32).all()
        assert (np.diff(bank[:,0].astype(int))>=0).all()
        assert len(r['trace'])==48
        rec = dict(key=row['key'],base=r['supply']+r['D']['build']+r['D']['execute'])
        for a in random.Random(row['key']+3481).sample('CM',2):
            w = np.array(meta['fits'][i//512]['H']['weights'][a],np.int32)
            assert w.shape==(9,)
            t = clock()
            trace = np.array(r['trace'],np.int32)
            assert trace.shape==(48,2)
            visits = ct.c_int()
            j = fn(bank.ctypes.data,trace.ctypes.data,w.ctypes.data,ct.byref(visits))
            assert 0<=j<1024
            raw = bytes(bank[j,1:])
            assert max(raw[:10])<5 and 0<raw[10]<31
            ns = clock()-t
            assert raw.hex()==r[a]['model']
            rec[a] = dict(ns=ns,visits=visits.value,index=j)
        rows.append(rec)
assert len(rows)==1536
with (root/'native.jsonl').open('x') as dst:
    for rec in rows:
        print(json.dumps(rec),file=dst)
rng = np.random.default_rng(3481)
base = np.array([r['base'] for r in rows])
out = {}
for a in 'CM':
    ns = np.array([r[a]['ns'] for r in rows])
    visits = np.array([r[a]['visits'] for r in rows])
    out[a] = dict(mean_ns=ns.mean(),range_median=np.quantile(ns,[0,.5,1]).tolist(),
                  mean_visits=visits.mean(),ratio=ns.mean()/base.mean())
    if a=='C':
        draws = []
        for _ in range(100):
            ix = rng.integers(512,size=(100,3,512))+np.arange(3)[None,:,None]*512
            draws.extend(ns[ix].sum((1,2))/base[ix].sum((1,2)))
        lo,hi = np.quantile(draws,[.005,.995])
        decision = 'UNCERTAIN'
        if lo<hi:
            if hi<.1:
                decision = 'PASS'
            elif lo>.1:
                decision = 'FAIL'
        out[a].update(interval=[lo,hi],decision=decision)
with (root/'native.json').open('x') as f:
    json.dump(out,f,indent=2)
print(out)
