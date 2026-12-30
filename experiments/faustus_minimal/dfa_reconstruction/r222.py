"""Cold stages in isolated processes, warm paired native calls in one process."""
import ctypes as ct
import hashlib
import json
from pathlib import Path
import random
import resource
import sys
import time
import numpy as np

clock = time.perf_counter_ns
root, so, mode = Path(sys.argv[1]),sys.argv[2],sys.argv[3]
arms = {'paired':'BT','baseline':'B','transpose':'T'}[mode]
lib = ct.CDLL(so)
for fn in (lib.setup,lib.prepare,lib.build_panel,lib.baseline_bytes,lib.transpose222):
    fn.restype = ct.c_size_t
lib.build_panel.argtypes = [ct.c_void_p]
lib.decode185.argtypes = [ct.c_int]+[ct.c_void_p]*3
lib.decode222.argtypes = [ct.c_void_p]*3
panel = np.array(json.load(open('results/r152/panels.json'))['panel'],np.int32)
assert panel.shape==(24,)
start = clock()
assert lib.setup()==3705306
meta = dict(common_ns=clock()-start)
if 'B' in arms:
    start = clock()
    assert lib.prepare() and lib.build_panel(panel.ctypes.data)
    meta.update(B_ns=clock()-start,B_bytes=lib.baseline_bytes())
if 'T' in arms:
    start = clock()
    size = lib.transpose222(int(mode=='transpose'))
    assert size
    meta.update(T_ns=clock()-start,T_bytes=size)


def call(arm,trace):
    start = clock()
    out = np.empty((1024,12),np.uint8)
    stats = np.zeros(6,np.int32)
    args = trace.ctypes.data,out.ctypes.data,stats.ctypes.data
    n = lib.decode185(2,*args) if arm=='B' else lib.decode222(*args)
    assert n==1024
    raw = out.tobytes()
    elapsed = clock()-start
    assert hashlib.sha256(raw).hexdigest()==ref['digest']
    return elapsed


with (root/(mode+'.jsonl')).open('x') as fh:
    for task,ref in zip(map(json.loads,(root/'tasks.jsonl').open()),
                        map(json.loads,(root/'runs.jsonl').open()),strict=True):
        key = task['key']
        assert key==ref['key']
        trace = np.array(task['trace'],np.int32)
        assert trace.shape==(40,2)
        if key%1000==0:
            for arm in arms:
                call(arm,trace)
        rng = random.Random(key)
        rounds = [{arm:call(arm,trace) for arm in rng.sample(arms,len(arms))}
                  for _ in range(3 if mode=='paired' else 1)]
        print(json.dumps(dict(key=key,rounds=rounds)),file=fh)
        assert time.process_time()<360
meta['peak_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
with (root/(mode+'.json')).open('x') as fh:
    json.dump(meta,fh,indent=2)
print(mode,meta)
