"""Fit R187 controls to R232 answers only."""
import json
from pathlib import Path
import resource
import sys
import time
import numpy as np
from r173 import fit, m

out = Path(sys.argv[1])
out.mkdir()
source = Path('results/r232')
tasks = map(json.loads,(source/'tasks.jsonl').open())
logs = map(json.loads,(source/'acquired.jsonl').open())
rows = []
for i,(task,log) in enumerate(zip(tasks,logs,strict=True)):
    assert task['key']==log['key']==(23201+i//256)*1000+i%256
    trace = task['trace']+log['trace']
    assert len(trace)==44
    rows.append(dict(F=dict(trace=trace)))
assert len(rows)==768
clock = time.perf_counter_ns
for block,seed in enumerate(range(23201,23204)):
    batch = rows[256*block:256*(block+1)]
    weights,mses,durations = [],[],[]
    for restart in range(4):
        start = clock()
        w,loss = fit(batch,seed+1000*restart,n=5)
        durations.append(clock()-start)
        assert np.isfinite(w).all() and np.isfinite(loss).all()
        weights.append(w)
        mses.append(loss)
        assert time.process_time()<600
    start = clock()
    best = np.argmin(mses,axis=0)
    select_ns = clock()-start
    np.savez(out/f'{seed}.npz',weights=weights,mses=mses,durations=durations,
             best=best,select_ns=select_ns)
    print(seed,time.process_time(),flush=True)
meta = dict(cpu=m.cpu_model_name(),python=sys.version,numpy=np.__version__,
            fit_peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
(out/'meta.json').write_text(json.dumps(meta,indent=2))
