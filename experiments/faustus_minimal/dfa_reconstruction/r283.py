"""Build a compact voting teacher and independently validate its compilation."""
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
from r250 import construct
from r264 import prepare
from r273 import build, callback, clock, library, m
from r275 import adapter


def task(lib,r,key):
    ref = r['arms']['0']
    evidence,x = build(lib,None,r['key'],r['gold'],'direct')
    assert evidence['trace']+evidence['extra']==ref['trace']
    assert x['table']==ref['table']
    start = clock()
    pool = np.frombuffer(bytes.fromhex(evidence['final']),np.uint8).reshape(16,12)
    loss = np.asarray(evidence['loss'],int)
    pack,compile_ns,bank,table,*_ = construct(key,pool,loss,16)
    assert len(table)==11 and max(table[:10])<5 and 0<table[10]<31
    elapsed = clock()-start
    ranked = pool[loss.argsort(kind='stable')]
    ranked[:,0] = np.sort(loss)
    short = dict(final=ranked.tobytes().hex(),bank=bank.hex(),table=table.hex(),
                 total_ns=x['total_ns']+elapsed)
    record = prepare(dict(key=key,gold=r['gold'],short=short))
    assert record['model']['d']==ref['table']
    record.update(acquisition_key=r['key'],direct_ns=x['total_ns'],pack_ns=pack,
                  compile_ns=compile_ns,other_ns=elapsed-pack-compile_ns,final=short['final'])
    return record


def main(root,path,extra):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    native,fallbacks = adapter(extra)
    setup = clock()-start
    with open('results/r282_retry/runs.jsonl') as src,(root/'inputs.jsonl').open('x') as dst:
        with patch.object(r260,'ask',native):
            for i,r in enumerate(map(json.loads,src)):
                assert r['key']==(28301+i//256)*10000+i%256
                key = (38401+i//256)*1000+i%256
                print(json.dumps(task(lib,r,key)),file=dst,flush=True)
                assert time.process_time()<360
    assert i==767
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,cpu_s=time.process_time(),fallbacks=len(fallbacks),
                compiler=subprocess.getoutput('cc -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
