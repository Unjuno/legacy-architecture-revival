"""Direct intervention on the R610 reverse index lifetime."""
import json
import gzip
import multiprocessing as mp
import os
from pathlib import Path
import random
import subprocess
import sys

import numpy as np
import scipy
from scipy.stats import t
from r610 import measure, seeds, load_db, digest, streams, memory

arms = ['sets','rebuild','memo']


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = load_db(archive)
    keys = sorted(lemmas)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                extract_parse_ns=prep,parent_kib=memory())
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ctx = mp.get_context('fork')
    with gzip.open(root/'runs.jsonl.gz','xt') as f:
        for seed in seeds:
            inputs = streams(keys,seed)
            row = dict(seed=seed)
            for arm in random.Random(seed+611).sample(arms,3):
                recv,send = ctx.Pipe(False)
                reset = arm=='rebuild'
                p = ctx.Process(target=measure,args=('sets' if reset else arm,lemmas,graph,inputs,send,reset))
                p.start()
                send.close()
                row[arm],outputs = recv.recv()
                p.join()
                assert p.exitcode==0
                out = [[b.hex() for b in group] for group in outputs]
                assert row.setdefault('output',out)==out
            print(json.dumps(row),file=f,flush=True)


def audit(root):
    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    source = Path(__file__).resolve().parents[1]/'results/r610/runs.jsonl.gz'
    with gzip.open(source,'rt') as f:
        for s,row,old in zip(seeds,rows,map(json.loads,f),strict=True):
            assert row['seed']==old['seed']==s and row['output']==old['output']
    totals = {}
    report = {}
    for arm in arms:
        setup = np.array([r[arm]['setup'] for r in rows])/1e6
        times = np.array([r[arm]['times'] for r in rows])/1e6
        assert times.shape==(12,4,3) and times.min()>0 and setup.min()>0
        totals[arm] = setup[:,0]+times[:,:,1].sum(1)
        report[arm] = dict(total_ms=totals[arm].mean(),range_ms=np.quantile(totals[arm],[0,.5,1]).tolist(),
                           cpu_ms=(setup[:,1]+times[:,:,2].sum(1)).mean())
    delta = 1-totals['sets']/totals['rebuild']
    radius = t.ppf(.975,11)*delta.std(ddof=1)/np.sqrt(12)
    lo,hi = delta.mean()-radius,delta.mean()+radius
    report['saving'] = [lo,delta.mean(),hi]
    report['status'] = 'PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN'
    report['transitions'] = {str(i)+str(j):int(np.sum(((totals['rebuild']<totals['memo'])==i)&
                                ((totals['sets']<totals['memo'])==j))) for i in (0,1) for j in (0,1)}
    print(report)
    path = root/'report.json'
    if path.exists():
        assert report==json.loads(path.read_text())
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    root,archive = map(Path,sys.argv[1:3])
    if sys.argv[3:]!=['check']:
        run(root,archive)
    audit(root)
