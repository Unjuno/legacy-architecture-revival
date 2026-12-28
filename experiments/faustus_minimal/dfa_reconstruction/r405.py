"""Choose the last slot without observing any final-batch reply."""
import ctypes as ct
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
import r403
from r402 import answer, choose, load


def select(tables, planned, key, arm):
    if len(tables)==1 or arm=='B':
        return planned[-1]
    used = set(planned[:-1])
    unused = [q for q in range(511) if q not in used]
    return choose(tables,unused,arm,random.Random(key+405000000) if arm=='R' else None)


def trial(row):
    key = row['key']
    trace = next(z['trace'] for z in row['runs'] if z['arm']=='H')
    w = np.array(row['w'],np.int32)
    bank = np.frombuffer(bytes.fromhex(row['pool']),np.uint8)
    tables,cost,ns = r403.solve(trace[:42],w,bank)
    planned = [q for q,_ in trace]
    data = dict(key=key,tables=b''.join(tables).hex(),cost=cost,screen_ns=ns)
    for arm in random.Random(key).sample('BTR',3):
        start = clock()
        q = select(tables,planned,key,arm)
        data[arm] = dict(q=q,choice_ns=clock()-start)
    gold = bytes(row['gold'][0]+[row['gold'][1]])
    rng = random.Random(key)
    u = [rng.random() for _ in range(48)][-1]
    for arm in random.Random(key+1).sample('BTR',3):
        z = data[arm]
        y = answer(gold,z['q'],u)
        models,loss,elapsed = r403.solve(trace[:47]+[[z['q'],y]],w,bank)
        z.update(y=y,model=models[0].hex(),loss=loss,solve_ns=elapsed)
    return data


if __name__=='__main__':
    root = Path(sys.argv[1])
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    r403.lib = ct.CDLL(sys.argv[2])
    r403.lib.solve403.argtypes = [ct.c_int]+[ct.c_void_p]*4+[ct.c_int,ct.c_void_p]
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                affinity=cpu,python=sys.version,numpy=np.__version__,
                gcc=subprocess.getoutput('g++ -dumpfullversion'),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'tasks.jsonl').open('x') as out:
        for row in load(404):
            print(json.dumps(trial(row)),file=out)
