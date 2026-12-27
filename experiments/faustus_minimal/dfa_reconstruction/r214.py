"""Select one executable DFA by agreement on unlabelled words."""
import ctypes as ct
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as clock

import numpy as np
from acquisition import acquire
from r212 import policy


def compare(lib, models):
    baseline = policy(models)
    lib.medoid.argtypes = [ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p]

    def choose(rec,pool,trace):
        baseline(rec,pool,trace)
        for name,length in [('short',8),('long',68)]:
            start = clock()
            body = np.ascontiguousarray(pool[pool[:,0]==pool[0,0],1:])
            if length==8:
                words = np.unpackbits(np.arange(256,dtype=np.uint8)[:,None],axis=1)
            else:
                rng = random.Random(rec['key']+7000000)
                raw = b''.join(rng.getrandbits(68).to_bytes(9,'big') for _ in range(256))
                words = np.unpackbits(np.frombuffer(raw,np.uint8).reshape(256,9),axis=1)[:,4:].copy()
            scores = np.empty(len(body),np.int32)
            i = lib.medoid(body.ctypes.data,len(body),words.ctypes.data,length,scores.ctypes.data)
            if not 0<=i<len(body):
                raise ValueError(i)
            model = body[i].tobytes()
            elapsed = clock()-start
            rec[name] = dict(model=list(model),ns=elapsed,scores=scores.tolist())
    return choose


if __name__=='__main__':
    root = Path(sys.argv[1])
    start = clock()
    models = {}
    for seed in range(18101,18104):
        with np.load(f'results/r181/{seed}.npz') as data:
            models[seed] = tuple(data[f'arr_{i}'] for i in range(4))
    load_ns = clock()-start
    acquire(root,sys.argv[2],21401,40,[i for i in range(189,214) if i!=199],None,
            initial_policy=compare(ct.CDLL(sys.argv[2]),models))
    with (root/'load.json').open('x') as out:
        json.dump(dict(load_ns=load_ns),out)
