"""Fit a rank distribution by replaying historical training shortlists."""
import ctypes as ct
import hashlib
import json
from pathlib import Path
import resource
import sys
import time

import numpy as np

start = time.perf_counter_ns()
lib = ct.CDLL(sys.argv[2])
lib.setup.restype = ct.c_longlong
assert lib.setup()==3705306 and lib.prepare()>0
lib.build_panel.argtypes = [ct.c_void_p]
panel = np.array(json.load(open('results/r152/panels.json'))['panel'],np.int32)
assert lib.build_panel(panel.ctypes.data)>0
lib.decode185.argtypes = [ct.c_int]+[ct.c_void_p]*3
pool = np.empty((1024,12),np.uint8)
stats = np.empty(6,np.int32)
setup = time.perf_counter_ns()-start
ranks = {}
for folder in ('r207','r208/frozen','r209'):
    path = Path('results')/folder
    for t,r in zip((path/'tasks.jsonl').open(),(path/'runs.jsonl').open(),strict=True):
        task,run = json.loads(t),json.loads(r)
        assert task['key']==run['key']
        trace = np.array(task['trace'],np.int32)
        assert trace.shape==(40,2)
        assert lib.decode185(2,trace.ctypes.data,pool.ctypes.data,stats.ctypes.data)==1024
        assert hashlib.sha256(pool.tobytes()).hexdigest()==run['digest']
        ids = np.argsort(run['48']['loss'],kind='stable')[:16]
        target = task['gold'][0]+[task['gold'][1]]
        hits = np.flatnonzero((pool[ids,1:]==target).all(1))
        ranks[task['key']] = int(hits[0]) if len(hits) else None
        assert time.process_time()<360
assert len(ranks)==1152
weights = [1+list(ranks.values()).count(i) for i in range(16)]
with Path(sys.argv[1]).open('x') as out:
    json.dump(dict(weights=weights,ranks=ranks,setup_ns=setup,
                   total_ns=time.perf_counter_ns()-start,
                   peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),out,indent=2)
