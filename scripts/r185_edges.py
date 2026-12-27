"""Cross-check panel validation, duplicate queries and conflicting labels."""
import ctypes as ct
import sys
import numpy as np
from dfa_five import catalogue, verify_optimum

lib = ct.CDLL(sys.argv[1])
lib.decode185.argtypes = [ct.c_int]+[ct.c_void_p]*3
lib.build_panel.argtypes = [ct.c_void_p]
lib.build_panel.restype = ct.c_size_t
assert lib.setup()==3705306 and lib.prepare()>0
t,valid = catalogue()
out = np.empty((1024,12),np.uint8)
stats = np.empty(6,np.int32)
x = np.zeros((40,2),np.int32)
panel = np.array([0,510]*12,np.int32)
x[:24,0] = panel
def decode(mode):
    return lib.decode185(mode,x.ctypes.data,out.ctypes.data,stats.ctypes.data)

assert decode(2)==-2
bad = panel.copy()
bad[-1] = 511
assert lib.build_panel(bad.ctypes.data)==0
assert lib.build_panel(panel.ctypes.data)>0
assert lib.build_panel(panel.ctypes.data)==0
for i in range(3):
    x[:,1] = [(j//2)%2 if i==2 else i for j in range(40)]
    x[24:,0] = np.arange(16)*31 if i==2 else i*510
    expected = [[s,*u,a] for s,u,a in verify_optimum(x.tolist(),t,valid,1024)]
    for mode in range(3):
        assert decode(mode)==1024 and out.tolist()==expected
x[0,0] = 1
assert decode(1)==decode(2)==-2
x[0,0] = 0
x[-1,1] = 2
assert decode(2)==-1
print('Three independent rankings in three modes, invalid panel and response checks passed.')
