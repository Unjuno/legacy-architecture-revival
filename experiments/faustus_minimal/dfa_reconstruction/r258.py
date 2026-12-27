"""Paired refresh benchmark and full downstream regression."""
import ctypes as ct
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from r257 import clock, library, m, task


def rows(path):
    with open('results/'+path+'/runs.jsonl') as f:
        return {r['key']: r for r in map(json.loads, f)}


def main(root, library_path, symbol="early258"):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    start = clock()
    lib = library(library_path)
    candidate = getattr(lib, symbol)
    setup = clock()-start
    lib.refresh256.argtypes = lib.early257.argtypes = candidate.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    tasks, prior, refs = map(rows, ['r249/tasks','r256','r257'])
    assert len(refs)==60
    methods = [lib.early257,candidate]
    out = np.empty((256,12),np.uint8)
    traces = {k: np.array(t['trace']+t['B']['trace']+t['A']['trace'],np.int32)
              for k,t in tasks.items() if k in refs}
    assert all(t.shape==(48,2) for t in traces.values())
    bad = np.zeros((48,2),np.int32)
    for col, value in [(0,511),(1,-1)]:
        bad.fill(0)
        bad[-1,col]=value
        assert methods[1](bad.ctypes.data,out.ctypes.data)==-2
    for label in (0,1):
        bad.fill(0)
        bad[:,1]=label
        assert methods[0](bad.ctypes.data,out.ctypes.data)==256
        expected = out.copy()
        assert methods[1](bad.ctypes.data,out.ctypes.data)==256
        assert np.array_equal(out,expected)
    with (root/'runs.jsonl').open('x') as log:
        for p in range(-1,4):
            for idx,(key,tr) in enumerate(traces.items()):
                ns = [0,0]
                first = (idx+p)%2
                for i in (first,1-first):
                    start = clock()
                    n = methods[i](tr.ctypes.data,out.ctypes.data)
                    ns[i] = clock()-start
                    assert n==256 and out.tobytes().hex()==refs[key]['early']['questions_pool']
                if p<0:
                    break
                print(json.dumps(dict(key=key,round=p,first=first,ns=ns)),file=log)
    lib.early257 = methods[1]
    with (root/'checks.jsonl').open('x') as log:
        for key,ref in refs.items():
            result = task(lib,tasks[key],prior[key])['early']
            for field,value in ref['early'].items():
                if not field.endswith('_ns'):
                    assert result[field]==value
            print(json.dumps(dict(key=key,**result)),file=log,flush=True)
            assert time.process_time()<360
    (root/'meta.json').write_text(json.dumps(dict(cpu=m.cpu_model_name(),affinity=cpu,
        python=sys.version,numpy=np.__version__,setup_ns=setup,cpu_s=time.process_time(),
        compiler=subprocess.getoutput('g++ -dumpfullversion'),
        revision=subprocess.getoutput('git rev-parse HEAD')),indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
