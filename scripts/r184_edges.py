"""Edge cases with many tied or conflicting responses, all rankings rescored."""
import ctypes as ct
import sys
import numpy as np
from dfa_five import catalogue, verify_optimum

lib = ct.CDLL(sys.argv[1])
lib.decode184.argtypes = [ct.c_int]+[ct.c_void_p]*3
assert lib.setup()==3705306 and lib.prepare()>0
t,valid = catalogue()
out = np.empty((1024,12),np.uint8)
stats = np.empty(5,np.int32)
for pairs in [[(0,0)]*40,[(510,1)]*40,[(0,i%2) for i in range(40)],
              [(i%20,i//20) for i in range(40)],[(i*13,i%2) for i in range(40)]]:
    x = np.array(pairs,np.int32)
    expected = [[s,*u,a] for s,u,a in verify_optimum(pairs,t,valid,1024)]
    for mode in range(2):
        assert lib.decode184(mode,x.ctypes.data,out.ctypes.data,stats.ctypes.data)==1024
        assert out.tolist()==expected
for pair in [(-1,1),(511,0),(22,2)]:
    x = np.array([pair]*40,np.int32)
    assert lib.decode184(1,x.ctypes.data,out.ctypes.data,stats.ctypes.data)==-1
print('Five exact rankings in both modes and three invalid inputs checked.')
