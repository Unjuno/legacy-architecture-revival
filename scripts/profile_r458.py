"""Post hoc attribution of near-tie rescore time. No change to selections."""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import leaf457

root,exe = map(Path,sys.argv[1:])
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
original = leaf457.score


def rescore(x,p):
    start = clock()
    v = original(x,p)
    stats.extend([len(x),clock()-start])
    return v


def native(x,p):
    start = clock()
    rec = np.empty(len(x),dtype=[('x','<f8',3),('policy','u1',158)])
    rec['x'],rec['policy'] = x,p
    v = np.frombuffer(subprocess.check_output([exe],input=rec.tobytes()),'<f8').copy()
    stats.extend([len(x),clock()-start])
    return v


leaf457.score = rescore
with (root/'profile.jsonl').open('x') as out:
    for s in range(45801,45825):
        lines = (root/f'{s}A.txt').read_text().splitlines()
        with np.load(root/f'{s}.npz') as f:
            z,y = f['z'],f['y']
        stats = []
        start = clock()
        trees,_ = leaf457.select(lines,z,y,native)
        duration = clock()-start
        assert trees['U']==(root/f'{s}U.txt').read_text().splitlines()
        print(json.dumps([s,duration,*stats]),file=out)
