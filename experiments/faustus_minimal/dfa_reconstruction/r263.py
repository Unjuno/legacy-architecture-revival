"""R263 certified early termination."""
import ctypes as ct
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

import numpy as np
from r260 import (callback, clock, excluded, five_targets,
                  library, m, verify)


from r261 import verify_short


from r262 import selective


def certificate(initial,boundary):
    cutoff = min(initial,boundary)

    def stop(loss,remaining):
        first,second = np.partition(loss,1)[:2]
        return int(first)+remaining < min(int(second),cutoff)

    return stop


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = excluded()
    for name in ('r240','r242','r249/tasks','r260','r261','r262'):
        with open('results/'+name+'/runs.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    start = clock()
    lib = library(path)
    lib.extend240.argtypes = [ct.c_int,ct.c_void_p,callback]+[ct.c_void_p]*3
    lib.refresh256.argtypes = lib.early259.argtypes = [ct.c_void_p]*2
    lib.audit257.argtypes = [ct.c_void_p,ct.c_char_p]+[ct.c_void_p]*3
    setup = clock()-start
    with (root/'runs.jsonl').open('x') as log:
        for seed in range(26301,26304):
            stream = five_targets(seed,seen)
            for i in range(256):
                key = seed*1000+i
                gold = next(stream)
                rec = dict(key=key,gold=gold)
                for short in (bool(i%2),not i%2):
                    rec['short' if short else 'full'] = selective(
                        lib,key,gold,certificate if short else None)
                x,y = rec['short'],rec['full']
                assert x['pool']==y['pool'] and x['cutoff']==y['cutoff']
                assert len(y['trace'])==52 and x['trace']==y['trace'][:len(x['trace'])]
                for row in (x,y):
                    if row['reason']=='rescan':
                        row['early'] = False
                        verify(lib,key,gold,row)
                    else:
                        verify_short(lib,key,gold,row)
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
