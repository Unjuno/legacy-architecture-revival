"""R261 paired acquisition with and without a final scan."""
import ctypes as ct
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

import numpy as np
from r260 import (build, callback, clock, count, excluded, five_targets,
                  library, m, scan, student, verify)


def verify_short(lib,key,gold,row):
    start = clock()
    table = bytes.fromhex(row['table'])
    assert student(key,bytes.fromhex(row['bank']))==table
    if key%1000%16==0:
        trace = row['trace']
        original = scan(lib,trace[:40])
        ranks = []
        for i,x in enumerate(original):
            t = bytes(x[1:])
            errors = [int(m.accepts(t[:10],t[10],m.WORDS[q])!=y) for q,y in trace]
            assert sum(errors[:40])==x[0]
            ranks.append((sum(errors),sum(errors[:48]),sum(errors[:40]),i,t))
        expected = b''.join(bytes([v[0]])+v[-1] for v in sorted(ranks)[:16])
        assert expected.hex()==row['final']
    target = bytes((*gold[0],gold[1]))
    row.update(exact=table==target,hits=count(table,target,70),audit_ns=clock()-start)


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260'):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    with (root/'runs.jsonl').open('x') as log:
        for seed in range(26101,26104):
            stream = five_targets(seed,seen)
            for i in range(256):
                key = seed*1000+i
                gold = next(stream)
                rec = dict(key=key,gold=gold)
                for short in (bool(i%2),not i%2):
                    rec['short' if short else 'full'] = build(lib,key,gold,False,shortlist=short)
                for field in ('trace','pool'):
                    assert rec['short'][field]==rec['full'][field]
                rec['full']['early'] = False
                verify(lib,key,gold,rec['full'])
                verify_short(lib,key,gold,rec['short'])
                del rec['short']['pool']  # identical to full
                print(json.dumps(rec),file=log,flush=True)
                assert time.process_time()<360
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,cpu_s=time.process_time(),rss_kib=resource.getrusage(0).ru_maxrss,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
