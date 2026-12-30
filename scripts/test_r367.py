"""Audit both observation policies and compare streaming winners with all machines."""
import ctypes as ct
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r350 import votes,run,equivalent


def check(root,so):
    lib = ct.CDLL(so)
    lib.init367()
    lib.check367.argtypes = [ct.c_void_p]*3
    with gzip.open('results/r365/tasks.jsonl.gz','rt') as f:
        old = list(map(json.loads,f))
    rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
    assert len(rows)==384
    for r,z in zip(old,rows,strict=True):
        key = z['key']
        assert key==r['key'] and z['A']==r['L']['trace']
        if 'fit' in r:
            weights = r['fit']['weights']
        assert z['w']==weights
        order = list(range(511))
        random.Random(key+610000000).shuffle(order)
        for q,y in z['A'][:36]:
            order.remove(q)
        assert z['P'][:36]==z['A'][:36] and [q for q,y in z['P'][36:]]==order[:12]
        t,b = r['gold']
        gold = t+[b]
        bank = np.frombuffer(bytes.fromhex(r['Cbank']['pool']),np.uint8).reshape(1024,12)
        v = votes(bank[:,1:])
        rng = random.Random(key+967000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = bytes(run(gold,x) for x in test)
        for a in 'AP':
            rng = random.Random(key)
            for q,y in z[a]:
                word = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                assert y==run(gold,word)^int(rng.random()<(.09 if len(word)>6 else .01))
            x = np.array(z[a],np.int32)
            w = np.array([weights[(q+1).bit_length()-1] for q,y in z[a]],np.int32)
            cost = w@(v[x[:,0]]!=x[:,1,None])
            assert bytes(bank[cost.argmin(),1:]).hex()==z[a+'B']['model']
            winner = np.empty(11,np.uint8)
            best = lib.check367(x.ctypes.data,w.ctypes.data,winner.ctypes.data)
            assert best==z[a+'S']['cost']<=cost.min()
            assert winner.tobytes().hex()==z[a+'S']['model']
            for arm in 'BS':
                rec = z[a+arm]
                model = bytes.fromhex(rec['model'])
                labels = bytes(run(model,x) for x in test)
                assert rec['exact']==equivalent(model,gold)
                assert labels.hex()==rec['labels'] and rec['correct']==sum(x==y for x,y in zip(labels,truth))
    print('Verified 768 exhaustive optima, 768 bank winners, 1536 products and 196608 labels')


if __name__=='__main__':
    check(Path(sys.argv[1]),sys.argv[2])
