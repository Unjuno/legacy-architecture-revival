"""Check the unchanged no-repeat compiled path against archived R357 logs."""
import ctypes as ct
import gzip
import json
import random
import sys
import numpy as np


def check(lib,r,weights):
    order = list(range(511))
    random.Random(r['key']+610000000).shuffle(order)
    for q,y in r['C'][:36]:
        order.remove(q)
    ids = np.array(order,np.int32)
    priority = np.rint(1e6*np.tanh(weights/2000)**2).astype(np.int32)
    bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8)
    asked = []

    @Answer
    def reply(q):
        asked.append(q)
        return r['C'][35+len(asked)][1]

    j = lib.acquire350(bank.ctypes.data,ids.ctypes.data,reply,priority.ctypes.data)
    assert 0<=j<1024 and asked==[q for q,y in r['C'][36:]]
    trace = np.asarray(r['C'],np.int32)
    visits = ct.c_int()
    k = lib.select348(bank.ctypes.data,trace.ctypes.data,weights.ctypes.data,ct.byref(visits))
    assert 0<=k<1024 and bytes(bank[12*k+1:12*k+12]).hex()==r['pred']['B']['model']


Answer = ct.CFUNCTYPE(ct.c_int,ct.c_int)
if __name__=='__main__':
    lib = ct.CDLL(sys.argv[1])
    lib.acquire350.argtypes = [ct.c_void_p,ct.c_void_p,Answer,ct.c_void_p]
    lib.select348.argtypes = [ct.c_void_p]*4
    with gzip.open('results/r357/tasks.jsonl.gz','rt') as f:
        for i,r in enumerate(map(json.loads,f)):
            if i%16==0:
                w = np.asarray(r['fit']['weights'],np.int32)
            check(lib,r,w)
    assert i==767
    print('Reproduced 768 historical R357 question sequences and weighted winners')
