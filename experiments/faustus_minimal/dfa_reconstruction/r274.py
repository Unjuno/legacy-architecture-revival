"""Profile the unchanged reference using temporary wrappers in one process."""
import ctypes as ct
from contextlib import ExitStack
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch
import numpy as np
import r260
import r273
from r273 import callback, clock, library, m


def profile(lib,key,gold):
    measured = {}

    def wrap(fn,label):
        def timed(*args):
            start = clock()
            value = fn(*args)
            elapsed = clock()-start
            name = args[1] if label=='query' else label
            measured[name] = elapsed
            return value
        return timed

    def capture(*args,**kwargs):
        value = original(*args,**kwargs)
        measured['stages'] = value['ns']
        measured['gate'] = value['gate_ns']
        return value

    original = r273.selective
    with ExitStack() as stack:
        for label in ('scan','query','ask'):
            stack.enter_context(patch.object(r260,label,wrap(getattr(r260,label),label)))
        stack.enter_context(patch.object(r273,'selective',capture))
        evidence,result = r273.build(lib,None,key,gold,'reference')
    first,sort,tail,rank,_,validation = measured.pop('stages')
    gate = measured.pop('gate')
    measured['sort'] = sort
    measured['gate'] = gate
    measured['rescan'] = rank-gate if evidence['reason']=='rescan' else 0
    measured['validation'] = validation
    measured['other'] = result['ns'][0]-sum(measured.values())
    assert first>=measured['scan']+measured['B']+measured['A']
    assert tail>=measured['ask'] and min(measured.values())>=0
    return evidence,result,measured


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    with open('results/r273/runs.jsonl') as src,(root/'runs.jsonl').open('x') as out:
        for i,r in enumerate(map(json.loads,src)):
            key,gold = r['key'],r['gold']
            row = dict(key=key,reason=r['evidence']['reason'],length=len(r['evidence']['trace']))
            for active in (bool(i%2),not i%2):
                if active:
                    e,x,row['parts'] = profile(lib,key,gold)
                else:
                    e,x = r273.build(lib,None,key,gold,'reference')
                assert e==r['evidence']
                assert all(x[k]==r['reference'][k] for k in ('bank','table'))
                row['instrumented' if active else 'plain'] = x['ns']
                assert sum(x['ns'])==x['total_ns']
            print(json.dumps(row),file=out,flush=True)
            assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,cpu_s=time.process_time(),compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
