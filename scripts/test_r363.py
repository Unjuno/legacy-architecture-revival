"""Audit balanced repeats and replay each distinct trace with full-bank votes."""
import ctypes as ct
import gzip
from itertools import permutations
import json
from multiprocessing import Pool
from pathlib import Path
import random
import sys
import numpy as np
from test_r362 import verify


def check(args):
    r,w = args
    orders = [''.join(x) for x in permutations('ALD')]
    assert [z['order'] for z in r['times']]==random.Random(r['key']+363).sample(orders,6)
    for timing in r['times']:
        for arm in 'ALD':
            assert len(timing[arm])==3 and min(timing[arm])>0
    loss = bytes.fromhex(r['Cbank']['pool'])[::12]
    assert r['route']==('A' if sum(x<=min(loss)+2 for x in loss)>=707 else 'L')
    return verify(args,offset=963000000)


def tasks(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            key = r['key']
            assert key==(36301+i//128)*10000+i%128
            if i%16==0:
                counts = (np.random.default_rng(key+363000000).random((64,9))<[.01]*7+[.09]*2).sum(0)
                w = np.rint(1000*np.log((65-counts)/(counts+1))).astype(int).tolist()
                assert w==r['fit']['weights']
            yield r,w


if __name__=='__main__':
    root = Path(sys.argv[1])
    lib = ct.CDLL(sys.argv[2])
    lib.init359()
    lib.check359.argtypes = [ct.c_void_p]*3
    history = set()
    for n in (361,362):
        with gzip.open(f'results/r{n}/tasks.jsonl.gz','rt') as f:
            history.update(tuple(r['gold'][0]) for r in map(json.loads,f))
    for i,(r,w) in enumerate(tasks(root)):
        if i%128:
            continue
        x = np.array(r['A']['trace'][:36],np.int32)
        bank = np.frombuffer(bytes.fromhex(r['Cbank']['pool']),np.uint8)
        u = np.ones(36,np.int32)
        assert lib.check359(x.ctypes.data,u.ctypes.data,bank.ctypes.data)==1
    with Pool(3) as pool:
        graphs = list(pool.imap(check,tasks(root)))
    assert len(graphs)==len(set(graphs))==384 and history.isdisjoint(graphs)
    print('Verified 2304 orders, 3 scalar banks, 13824 adaptive selections and 147456 labels')
