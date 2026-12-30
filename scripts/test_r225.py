"""Stress catalogue tie order, repeated observations and input bounds."""
import ctypes as ct
import json
import sys
import numpy as np

lib = ct.CDLL(sys.argv[1])
lib.setup.restype = ct.c_longlong
lib.build_panel.argtypes = [ct.c_void_p]
lib.decode185.argtypes = [ct.c_int]+[ct.c_void_p]*3
lib.decode225.argtypes = [ct.c_int]*2 + [ct.c_void_p]*3
assert lib.setup()==3705306 and lib.prepare()
panel = np.array(json.load(open('results/r152/panels.json'))['panel'],np.int32)
assert lib.build_panel(panel.ctypes.data) and lib.transpose222(0)
trace = np.zeros((40,2),np.int32)
out = np.empty((1024,12),np.uint8)
stats = np.empty(6,np.int32)
args = trace.ctypes.data,out.ctypes.data,stats.ctypes.data
for q in (0,510):
    trace[:,0] = q
    for bits in (np.zeros(40),np.ones(40),np.arange(40)%2):
        trace[:,1] = bits
        assert lib.decode185(0,*args)==1024
        ref = out.copy()
        for mode in range(4):
            for measure in range(2):
                assert lib.decode225(mode,measure,*args)==1024
                assert np.array_equal(ref,out)
for row in [(-1,0),(511,0),(0,2),(0,-1)]:
    trace[0] = row
    for mode in range(4):
        assert lib.decode225(mode,0,*args)==-2
assert lib.decode225(4,0,*args)==-3
print('48 tie comparisons, 16 malformed traces and invalid mode passed.')
