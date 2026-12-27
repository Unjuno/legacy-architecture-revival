"""Audit balanced repeats and replay each distinct trace with full-bank votes."""
import ctypes as ct
import gzip
import json
from multiprocessing import Pool
from pathlib import Path
import random
import sys
import numpy as np
from test_r362 import verify


def check(args):
    r,w = args
    orders = ''.join(random.Random(r['key']+365).sample(['PS','SP'],2))
    assert ''.join(t['arm'] for t in r['times'])==orders
    assert 0<=r['skipped']<=r['blocks'] and len(orders)==4
    assert len(r['hist'])==33 and sum(r['hist'])==r['blocks']==(r['graphs']+31)//32
    assert r['hist'][0]==r['skipped']
    return verify(args,offset=965000000,arms='L')


def tasks(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            key = r['key']
            assert key==(36501+i//128)*10000+i%128
            if i%16==0:
                counts = (np.random.default_rng(key+365000000).random((64,9))<[.01]*7+[.09]*2).sum(0)
                w = np.rint(1000*np.log((65-counts)/(counts+1))).astype(int).tolist()
                assert w==r['fit']['weights']
            yield r,w


if __name__=='__main__':
    root = Path(sys.argv[1])
    lib = ct.CDLL(sys.argv[2])
    lib.init359()
    lib.histogram365.argtypes = [ct.c_void_p]*2
    lib.check359.argtypes = [ct.c_void_p]*3
    history = set()
    for n in (361,362,363,364):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as f:
            history.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    for i,(r,w) in enumerate(tasks(root)):
        if i%128:
            continue
        x = np.array(r['L']['trace'][:36],np.int32)
        bank = np.frombuffer(bytes.fromhex(r['Cbank']['pool']),np.uint8)
        u = np.ones(36,np.int32)
        hist = np.zeros(33,np.int32)
        assert lib.histogram365(x.ctypes.data,hist.ctypes.data)==r['graphs']
        assert hist.tolist()==r['hist']
        assert lib.check359(x.ctypes.data,u.ctypes.data,bank.ctypes.data)==1
    with Pool(3) as pool:
        graphs = list(pool.imap(check,tasks(root)))
    assert len(graphs)==len(set(graphs))==384 and history.isdisjoint(graphs)
    print('Verified 1536 timings, 3 scalar banks, 4608 adaptive selections and 49152 labels')
