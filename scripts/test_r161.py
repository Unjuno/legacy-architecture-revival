"""Differential tests for compiled R161 voting, including tied choices."""
import ctypes as c
import sys
import numpy as np

vote = c.CDLL(sys.argv[1]).vote
vote.argtypes = [c.c_void_p,c.POINTER(c.c_uint32),c.c_int]
rng = np.random.default_rng(161)
for trial in range(512):
    data = rng.integers(0,2,(257,511),dtype=np.uint8)
    ids = rng.choice(257,128,replace=False)
    data[ids[1]] = data[ids[0]]
    subset = rng.choice(511,trial,replace=False)
    data[ids[1],subset] ^= 1
    if trial%8==0:
        data[ids[2:65]] = 0
        data[ids[65:]] = 1
    opts = sorted(subset)
    expected = min(opts,key=lambda j: abs(64-int(data[ids,j].sum())),default=-1)
    for sparse in (0,1):
        assert vote(data.ctypes.data,(c.c_uint32*128)(*ids),sparse)==expected
print('512 separator widths passed for both modes')
