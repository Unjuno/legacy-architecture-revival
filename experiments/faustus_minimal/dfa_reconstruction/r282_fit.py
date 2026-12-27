"""Use every certified answer. Group equal lengths for R173 training."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import sys
import time
import numpy as np
from r173 import fit
from r280 import main as acquire

clock = time.perf_counter_ns


def train(job):
    out,seed,rows = job
    weights = np.empty((4,256,55),np.float32)
    losses = np.empty((4,256))
    durations = []
    groups = {}
    for i,r in enumerate(rows):
        groups.setdefault(len(r['F']['trace']),[]).append(i)
    for j in range(4):
        start = clock()
        for length,ids in groups.items():
            assert 48<=length<=56
            w,y = fit([rows[i] for i in ids],seed+1000*j+10000*length,n=5)
            weights[j,ids] = w
            losses[j,ids] = y
            assert time.process_time()<600
        durations.append(clock()-start)
        print(seed,j,time.process_time(),flush=True)
    assert np.isfinite(weights).all() and np.isfinite(losses).all()
    start = clock()
    best = losses.argmin(0)
    elapsed = clock()-start
    np.savez(out/f'{seed}.npz',weights=weights,mses=losses,durations=durations,
             best=best,select_ns=elapsed,cpu_s=time.process_time())


if __name__=='__main__':
    root = Path(sys.argv[1])
    cpus = os.sched_getaffinity(0)
    acquire(root,sys.argv[2],sys.argv[3],'r282')
    os.sched_setaffinity(0,cpus)
    meta = json.loads((root/'meta.json').read_text())
    setup = (meta['setup_ns']+meta['load_ns'])/768
    rows = []
    with (root/'runs.jsonl').open() as src,(root/'acquired.jsonl').open('x') as dst:
        for i,r in enumerate(map(json.loads,src)):
            a = r['arms']['0']
            seed = 28201+i//256
            assert r['key']==seed*10000+i%256
            rows.append(dict(F=dict(trace=a['trace'])))
            print(json.dumps(dict(key=seed*1000+i%256,model=list(bytes.fromhex(a['table'])),
                                  total_ns=a['ns']+setup)),file=dst)
    assert len(rows)==768
    start = clock()
    with mp.get_context('fork').Pool(3) as pool:
        pool.map(train,[(root,28201+i,rows[256*i:256*i+256]) for i in range(3)])
    (root/'training.json').write_text(json.dumps(dict(wall_ns=clock()-start,workers=3)))
