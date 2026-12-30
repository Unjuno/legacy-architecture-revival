"""Exhaustively compare streaming builds with R177 in separate processes."""
import ctypes as ct
import json
from pathlib import Path
import subprocess
import sys

if len(sys.argv)==3:
    records = {}
    for mode in ('S','D'):
        records[mode] = int(subprocess.check_output([sys.executable,*sys.argv,mode]))
    with (Path(sys.argv[1])/'audit.json').open('x') as out:
        json.dump(records,out)
    print(records)
else:
    lib = ct.CDLL(sys.argv[2])
    lib.build223.restype = ct.c_size_t
    lib.setup.restype = ct.c_longlong
    assert lib.build223(int(sys.argv[3]=='D'))==84723248
    assert lib.setup()==3705306
    n = lib.audit223()
    assert n==160675
    print(n)
