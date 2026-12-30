"""Time exact R222 shortlist replay. Run from repository root."""
import ctypes as ct
import hashlib
import json
import random
import resource
import sys
import time
from pathlib import Path

import numpy as np

root = Path(sys.argv[1])
root.mkdir()
lib = ct.CDLL(sys.argv[2])
lib.build223.restype = ct.c_size_t
lib.decode225.argtypes = [ct.c_int]*2 + [ct.c_void_p]*3
clock = time.perf_counter_ns
start = clock()
size = lib.build223(1)
setup = clock()-start
assert size == 84723248
names = ('B','V','C','VC')


def call(name, measure=0):
    start = clock()
    out = np.empty((1024,12),np.uint8)
    stats = np.zeros(6,np.int32)
    n = lib.decode225(names.index(name),measure,trace.ctypes.data,out.ctypes.data,stats.ctypes.data)
    raw = out.tobytes()
    elapsed = clock()-start
    assert n == 1024 and hashlib.sha256(raw).hexdigest() == ref['digest'], (key,name,measure)
    return stats[:3].tolist() if measure else elapsed


old = Path('results/r222')
with (root/'runs.jsonl').open('x') as fh:
    for task,ref in zip(map(json.loads,(old/'tasks.jsonl').open()),
                        map(json.loads,(old/'runs.jsonl').open()),strict=True):
        key = task['key']
        assert key == ref['key']
        trace = np.array(task['trace'],np.int32)
        assert trace.shape == (40,2)
        if key%1000 == 0:
            for name in names:
                call(name)
        rng = random.Random(key)
        rounds = [{name:call(name) for name in rng.sample(names,4)} for _ in range(5)]
        work = {name:call(name,1) for name in names}
        print(json.dumps(dict(key=key,rounds=rounds,work=work,digest=ref['digest'])),file=fh)
        assert time.process_time() < 360
meta = dict(cpu=next(x.strip() for x in open('/proc/cpuinfo') if x.startswith('model name')),
            python=sys.version,numpy=np.__version__,setup_ns=setup,index_bytes=size,
            cpu_s=time.process_time(),peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
(root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
