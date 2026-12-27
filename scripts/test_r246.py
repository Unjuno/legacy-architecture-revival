"""Positive width control and shortcut invariants, separate from study tasks."""
import ctypes as ct
import sys

import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r246 import compile_options

lib = ct.CDLL(sys.argv[1])
lib.verify246.argtypes = [ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_char_p,ct.c_void_p]
lib.verify246.restype = None
# Eight complementary pairs cancel on every input. The seventeenth
# table rejects everything, giving an exactly representable teacher.
tables = np.array([[0,1]*5+[mask] for mask in [1,2]*8+[0]],np.uint8)
loss = np.zeros(17,int)
choices,errors = compile_options(lib,5,tables,loss,np.ones(17,int),False)
assert errors[16]==0 and min(errors[:16])>0
assert choices[16] in (0,1) and choices[64]==choices[256]==choices[1024]==16
# Giving the first model one fewer error forces a strict majority.
loss[1:] = 1
choices,errors = compile_options(lib,5,tables,loss,19**(1-loss),True)
assert set(choices.values())=={0} and errors[0]==0
# Equal opposing votes resolve to the leader.
choices,errors = compile_options(lib,5,tables[:16],np.zeros(16,int),np.ones(16,int),False)
assert set(choices.values())=={0} and errors[1]==256
print('Width, majority and tied vote fixtures passed')
