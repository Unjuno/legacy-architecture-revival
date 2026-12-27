"""Counterbalanced native acquisition replication."""
from r275 import adapter, original
from r273 import excluded, five_targets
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

def main(root,path,extra):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261','r262','r263','r273'):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    for name in ('r265','r267','r269','r270'):
        with open('results/'+name+'/screen.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    start = clock()
    native,fallbacks = adapter(extra)
    load = clock()-start
    with (root/'runs.jsonl').open('x') as out:
        for seed in range(27601,27604):
            stream = five_targets(seed,seen)
            for i in range(512):
                key = seed*10000+i
                gold = next(stream)
                order = 'BAAB' if i%2 else 'ABBA'
                rec = dict(key=key,gold=gold,order=order,ns=[])
                for j,arm in enumerate(order):
                    with patch.object(r260,'ask',native if arm=='B' else original):
                        e,x = build(lib,None,key,gold,'reference')
                    if j==0:
                        rec.update(evidence=e,bank=x['bank'],table=x['table'])
                    assert e==rec['evidence'] and x['bank']==rec['bank'] and x['table']==rec['table']
                    rec['ns'].append(x['ns'])
                print(json.dumps(rec),file=out,flush=True)
                assert time.process_time()<480
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,load_ns=load,cpu_s=time.process_time(),fallbacks=len(fallbacks),
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
