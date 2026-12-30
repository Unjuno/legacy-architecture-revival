"""Post hoc synthetic kernel diagnostic. Supply optimized and scalar libraries."""
import ctypes as c
import json
import sys
import time
import numpy as np

rng = np.random.default_rng(16104)
funcs = {}
for name,path in zip(('default','scalar'),sys.argv[1:],strict=True):
    f = c.CDLL(path).vote
    f.argtypes = [c.c_void_p,c.POINTER(c.c_uint32),c.c_int]
    funcs[name] = f
results = {}
for width in (8,96,256,511):
    times = results[width] = {}
    for _ in range(21):
        t = rng.integers(0,2,(128,511),dtype=np.uint8)
        t[1] = t[0]
        t[1,rng.choice(511,width,replace=False)] ^= 1
        ptr = t.ctypes.data
        ids = (c.c_uint32*128)(*range(128))
        expected = funcs['default'](ptr,ids,0)
        for i in rng.permutation(4):
            name = ('default','scalar')[i//2]
            f = funcs[name]
            mode = int(i%2)
            assert f(ptr,ids,mode)==expected
            start = time.perf_counter_ns()
            for j in range(100):
                f(ptr,ids,mode)
            times.setdefault(name+str(mode),[]).append((time.perf_counter_ns()-start)/100)
print(json.dumps(results,indent=2))
