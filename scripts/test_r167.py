"""Compare both R167 kernels against stable lexicographic ranking."""
import ctypes as c
import sys
import numpy as np

rank = c.CDLL(sys.argv[1]).rank16
rank.argtypes = [c.c_void_p,c.c_uint32,c.c_void_p,c.c_int]
rank.restype = None
rng = np.random.default_rng(167)
count = 0
for n in (1,15,16,17,128,56014):
    for levels in (1,2,29,256):
        for _ in range(8):
            x = rng.integers(0,levels,n,dtype=np.uint8)
            for loss in (x,np.sort(x),np.sort(x)[::-1].copy()):
                expected = np.lexsort((np.arange(n),loss))
                for mode in (0,1):
                    size = min(n,16) if mode else n
                    out = np.full(size+2,2**32-1,dtype=np.uint32)
                    rank(loss.ctypes.data,n,out[1:].ctypes.data,mode)
                    assert out[0]==out[-1]==2**32-1
                    assert np.array_equal(out[1:-1],expected[:size])
                    count += 1
print(count,'rankings passed')
