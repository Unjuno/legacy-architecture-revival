"""Direct transitions and all valid masks, independent of indexed scan."""
import ctypes as ct
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r229 import library, source

lib = library(sys.argv[2])
lib.check229.argtypes = [ct.c_void_p]*2
rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').open()))
assert len(rows)==384
out = np.empty(12,np.uint8)
for r,ref in zip(rows,map(json.loads,source.open()),strict=True):
    assert r['key']==ref['key']
    trace = np.array(ref['trace']+ref['L']['extra'],np.int32)
    assert trace.shape==(56,2)
    n = lib.check229(trace.ctypes.data,out.ctypes.data)
    assert n==r['first'][0] and out.tolist()==r['first']
    assert r['model']==(out[1:].tolist() if n<r['best'] else ref['L']['model'])
print('384 exhaustive reference winners and strict replacements verified')
