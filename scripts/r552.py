"""Distribution-free finite-output relaxation on the R551 prior."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time
import numpy as np
from r551 import draw,interval


def summarize(rows):
    assert len(rows)==1024 and all([sum(v) for v in r["counts"]]==[512,512] for r in rows)
    bounds = []
    for k in range(6):
        high,low = [],[]
        for r in rows:
            a,b = np.array(r['counts'])
            high.append(np.sort(a+b)[-(1<<k):].sum()/1024)
            chosen = np.argsort(-a,kind='stable')[:1<<k]
            low.append(b[chosen].sum()/512)
        upper = interval(np.array(high),tails=12)
        lower = interval(np.array(low),tails=12)
        bounds.append(dict(bits=k,optimistic=upper,feasible=lower,
                           status='PASS' if upper[2]<.99 else 'FAIL' if lower[0]>=.99 else 'UNCERTAIN'))
    return dict(primary=bounds[4]['status'],bounds=bounds)


def main(root):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    start = time.perf_counter()
    rows = []
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(55201,55205):
            for trial in range(256):
                chains,d,group,_,ranks = draw(seed,trial,1024)
                assert ranks.shape==(1024,24)
                assert (np.diff(ranks[:,chains],axis=2)>0).all()
                bits = ((group[:,None]>>np.arange(24))&1)*d
                truth = (bits@(1<<(23-ranks.T))).argmax(axis=0)
                counts = [np.bincount(v,minlength=64).tolist() for v in np.split(truth,2)]
                rows.append(dict(seed=seed,trial=trial,counts=counts))
                print(json.dumps(rows[-1],separators=(',',':')),file=f)
    result = summarize(rows)
    (root/'report.json').write_text(json.dumps(result,indent=2)+'\n')
    meta = dict(seconds=time.perf_counter()-start,revision=subprocess.getoutput('git rev-parse HEAD'),
                python=sys.version,numpy=np.__version__,cpu=list(os.sched_getaffinity(0)),
                hw=subprocess.getoutput('grep -m1 "model name" /proc/cpuinfo'),
                MHz=subprocess.getoutput('grep -m1 MHz /proc/cpuinfo'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    main(Path(sys.argv[1]))
