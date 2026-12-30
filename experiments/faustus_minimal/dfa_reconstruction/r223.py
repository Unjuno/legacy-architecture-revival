"""Run one isolated cold job or launch the registered randomized sequence."""
import ctypes as ct
import hashlib
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

root, so = Path(sys.argv[1]),sys.argv[2]
if len(sys.argv)==3:
    root.mkdir()
    with (root/'sequence.jsonl').open('x') as fh:
        for seed in range(22201,22204):
            rng = random.Random(seed)
            for rep in range(3):
                for arm in rng.sample('BTSD',4):
                    print(json.dumps([seed,rep,arm]),file=fh,flush=True)
                    subprocess.run([sys.executable,*sys.argv,str(seed),str(rep),arm],check=True)
    sys.exit()

import numpy as np

seed,rep,arm = int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
lib = ct.CDLL(so)
for fn in (lib.setup,lib.prepare,lib.build_panel,lib.baseline_bytes,lib.transpose222,lib.build223):
    fn.restype = ct.c_size_t
lib.build_panel.argtypes = [ct.c_void_p]
lib.decode185.argtypes = [ct.c_int]+[ct.c_void_p]*3
lib.decode222.argtypes = [ct.c_void_p]*3
panel = np.array(json.load(open('results/r152/panels.json'))['panel'],np.int32)
assert panel.shape==(24,)
clock = time.perf_counter_ns
start = clock()
if arm in 'SD':
    size = lib.build223(int(arm=='D'))
else:
    assert lib.setup()==3705306
    if arm=='B':
        assert lib.prepare() and lib.build_panel(panel.ctypes.data)
        size = lib.baseline_bytes()
    else:
        size = lib.transpose222(1)
elapsed = clock()-start
assert size
meta = dict(seed=seed,rep=rep,arm=arm,setup_ns=elapsed,index_bytes=size,
            setup_peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
old = Path('results/r222')
times = []
for task,ref in zip(map(json.loads,(old/'tasks.jsonl').open()),
                    map(json.loads,(old/'runs.jsonl').open()),strict=True):
    if task['key']//1000!=seed:
        continue
    assert task['key']==ref['key']==seed*1000+len(times)
    trace = np.array(task['trace'],np.int32)
    assert trace.shape==(40,2)
    start = clock()
    out = np.empty((1024,12),np.uint8)
    stats = np.zeros(6,np.int32)
    args = trace.ctypes.data,out.ctypes.data,stats.ctypes.data
    n = lib.decode185(2,*args) if arm=='B' else lib.decode222(*args)
    assert n==1024
    raw = out.tobytes()
    times.append(clock()-start)
    assert hashlib.sha256(raw).hexdigest()==ref['digest']
assert len(times)==128 and time.process_time()<360
meta.update(scan_ns=times,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
with (root/f'{seed}-{rep}-{arm}.json').open('x') as out:
    json.dump(meta,out)
