"""Synthetic edge banks with repeated candidates and deterministic ties."""
from pathlib import Path
import sys
import random
import ctypes as ct
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments/faustus_minimal/dfa_reconstruction'))
from r325 import Answer,native
from r321 import weighted,predictions

lib = ct.CDLL(sys.argv[1])
lib.acquire325.argtypes = [ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,Answer]
for n in [1,2,31,1024]:
    for key in range(4):
        rng = np.random.default_rng(key)
        bank = rng.integers(0,5,(n,12),dtype=np.uint8)
        bank[:,0] = 0
        bank[:,11] = rng.integers(1,31,n)
        if key==0:
            bank[:] = bank[0]
        if key==1:
            bank[1::2,0] = 1
        trace = [[i,0] for i in range(36)]
        oracle = lambda q: (q+key)%2
        raw = native(lib,key,bank,trace,oracle)
        order = list(range(511))
        random.Random(key+610000000).shuffle(order)
        available = [q for q in order if q>=36]
        loss = bank[:,0].astype(int)
        votes = predictions(bank[:,1:])
        for q,y in trace[36:]:
            assert q==weighted(loss,votes,available) and y==oracle(q)
            available.remove(q)
            loss += votes[:,q]!=y
        assert raw==bytes(bank[loss.argmin(),1:])
print('16 native edge banks passed')
