"""Equal versus likelihood-weighted question selection at identical budget."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import numpy as np
from r285 import build_record, clock, exclusions, five_targets, load, m


def main(root,path):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions('r282',('r280','r281','r282','r282_retry'))
    with open('results/r285/inputs.jsonl') as src:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    start = clock()
    lib = load(path)
    lib.weighted286.argtypes = lib.three285.argtypes
    setup = clock()-start
    with ExitStack() as stack:
        files = {}
        for arm in 'BX':
            folder = root/arm
            folder.mkdir()
            files[arm] = stack.enter_context((folder/'inputs.jsonl').open('x'))
        for seed in range(28601,28604):
            stream = five_targets(seed,seen)
            for i in range(768):
                gold = next(stream)
                source = seed*10000+i
                key = (seed+10100)*1000+i
                for arm in ('BX' if i%2==0 else 'XB'):
                    r = build_record(lib,source,key,gold,weighted=arm=='X')
                    print(json.dumps(r),file=files[arm])
                assert time.process_time()<600
    meta = dict(cpu=m.cpu_model_name(),affinity=cpu,python=sys.version,numpy=np.__version__,
                setup_ns=setup,cpu_s=time.process_time(),compiler=subprocess.getoutput('cc -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    for arm in 'BX':
        (root/arm/'meta.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
