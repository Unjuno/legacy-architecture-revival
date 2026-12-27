"""R262 selective final scan."""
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


from r261 import verify_short
from r257 import update


def decide(cutoff,loss):
    if loss[15]<cutoff:
        return 'complete'
    if loss[0]<cutoff and loss[0]<loss[1]:
        return 'majority'
    return 'rescan'


def selective(lib,key,gold,stop=None,*,defer=False):
    gate = {}

    def select(original,pool,last):
        start = clock()
        cutoff = int(original[-1,0])
        loss = update(pool,last)
        ids = np.lexsort((original[:,0],pool[:,0],loss))[:16]
        final = original[ids]
        final[:,0] = loss[ids]
        reason = decide(cutoff,final[:,0])
        gate.update(reason=reason,cutoff=cutoff,short_final=final.tobytes().hex(),
                    gate_ns=clock()-start)
        return None if reason=='rescan' else final

    return dict(build(lib,key,gold,False,selector=select,stop=stop,defer=defer),**gate)


def challenge(lib,root):
    cases = []
    with open('results/r261/runs.jsonl') as src:
        for r in map(json.loads,src):
            if r['short']['table']==r['full']['table']:
                continue
            x = selective(lib,r['key'],r['gold'])
            assert x['reason']=='rescan' and x['short_final']==r['short']['final']
            assert all(x[k]==r['full'][k] for k in ('trace','bank','table'))
            cases.append(dict(key=r['key'],**x))
    assert len(cases)==5
    (root/'challenge.json').write_text(json.dumps(cases))


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261'):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    with (root/'runs.jsonl').open('x') as log:
        for seed in range(26201,26204):
            stream = five_targets(seed,seen)
            for i in range(256):
                key = seed*1000+i
                gold = next(stream)
                rec = dict(key=key,gold=gold)
                for short in (bool(i%2),not i%2):
                    if short:
                        rec['short'] = selective(lib,key,gold)
                    else:
                        rec['full'] = build(lib,key,gold,False)
                for field in ('trace','pool'):
                    assert rec['short'][field]==rec['full'][field]
                rec['full']['early'] = False
                verify(lib,key,gold,rec['full'])
                x = rec['short']
                if x['reason']=='rescan':
                    x['early'] = False
                    verify(lib,key,gold,x)
                else:
                    verify_short(lib,key,gold,x)
                del rec['short']['pool']  # identical to full
                print(json.dumps(rec),file=log,flush=True)
                assert time.process_time()<360
    challenge(lib,root)
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,cpu_s=time.process_time(),rss_kib=resource.getrusage(0).ru_maxrss,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
