"""Check every retrieved row's SIMD votes independently."""
import ctypes as ct
import json
from pathlib import Path
import sys
import numpy as np
from check_r391 import check,read
from test_r350 import votes

if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root,reuse=True)
    lib = ct.CDLL(sys.argv[2])
    lib.expand393.argtypes = [ct.c_void_p,ct.c_void_p]
    lib.expand393.restype = None
    out = np.empty((1024,512),np.uint8)
    for row in read(root):
        bank = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12)
        lib.expand393(bank.ctypes.data,out.ctypes.data)
        assert np.array_equal(out[:,:511].T,votes(bank[:,1:])) and not out[:,511].any()
    result['selection']['arm'] = 'S'
    result['total']['arm'] = 'H'
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
