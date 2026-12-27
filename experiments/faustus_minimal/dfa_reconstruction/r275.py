"""Native tail on the frozen R273 reference path."""
import ctypes as ct
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch
import numpy as np
import r260
from r273 import build, callback, clock, library, m

stop_type = ct.CFUNCTYPE(ct.c_int,ct.POINTER(ct.c_uint8),ct.c_int)
original = r260.ask


def adapter(path):
    fn = ct.CDLL(path).ask275
    fn.argtypes = [ct.c_void_p,callback,stop_type,ct.c_void_p]
    fallbacks = []

    def ask(pool,answer,stop):
        assert pool.shape==(256,12) and pool.dtype==np.uint8 and pool.flags.c_contiguous
        trace = np.empty((4,2),np.int32)
        errors = []

        def stopped(ptr,n):
            try:
                return int(stop(np.ctypeslib.as_array(ptr,shape=(256,)),n))
            except Exception as exc:
                errors.append(exc)
                return 1

        def label(q,j):
            try:
                return int(answer(q,j))
            except Exception as exc:
                errors.append(exc)
                return -1

        n = fn(pool.ctypes.data,callback(label),stop_type(stopped),trace.ctypes.data)
        if errors:
            raise errors[0]
        if n==-2:
            fallbacks.append(1)
            return original(pool,answer,stop)
        if n<0:
            raise ValueError(n)
        return trace[:n].tolist()
    return ask,fallbacks


def main(root,path,extra):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    start = clock()
    native,fallbacks = adapter(extra)
    load = clock()-start
    with open('results/r273/runs.jsonl') as src,(root/'runs.jsonl').open('x') as out:
        for i,r in enumerate(map(json.loads,src)):
            rec = dict(key=r['key'])
            for name in (('native','base') if i%2 else ('base','native')):
                with patch.object(r260,'ask',native if name=='native' else original):
                    e,x = build(lib,None,r['key'],r['gold'],'reference')
                assert e==r['evidence']
                assert all(x[k]==r['reference'][k] for k in ('bank','table'))
                rec[name] = x['ns']
            print(json.dumps(rec),file=out,flush=True)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,load_ns=load,cpu_s=time.process_time(),fallbacks=len(fallbacks),
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
