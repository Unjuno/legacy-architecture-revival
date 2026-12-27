import ctypes as c
import numpy as np
import sys

lib = c.CDLL(sys.argv[1])
lib.init_lookup.restype = None
lib.init_lookup()
lib.accumulate.argtypes = [c.c_void_p,c.c_void_p,c.c_size_t,c.c_uint]
lib.accumulate.restype = None
rng = np.random.default_rng(169)
checks = 0
for n in [*range(32),2048,56014]:
    bits = rng.integers(256,size=(n+7)//8,dtype=np.uint8)
    if n==2048:
        bits = np.arange(256,dtype=np.uint8)
    for y in (0,1):
        loss = rng.integers(28,size=n+2,dtype=np.uint8)
        expected = loss.copy()
        expected[1:-1] += np.unpackbits(bits,count=n)^y
        lib.accumulate(loss[1:-1].ctypes.data,bits.ctypes.data,n,y)
        assert np.array_equal(loss,expected)
        checks += 1
print(checks,'updates passed')
