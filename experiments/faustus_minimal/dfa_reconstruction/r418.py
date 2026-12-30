"""Pack the fixed legal logits and archive native timings and tables."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as clock
import numpy as np
from r416 import MASK,specs


def main(root,exe):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),affinity=cpu,
                revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,gcc=subprocess.getoutput('g++ -dumpfullversion'),fits=[])
    seen = set(specs())
    rows = []
    for seed in range(41801,41804):
        rng = random.Random(seed)
        for _ in range(128):
            while True:
                t = sorted(rng.sample(range(1,36),2),reverse=True)+[rng.randint(1,30)]
                if tuple(t) not in seen:
                    seen.add(tuple(t))
                    rows.append(dict(spec=t,seed=seed,runs=[],models=[]))
                    break
    for fit in range(41611,41614):
        start = clock()
        with np.load(f'results/r417/{fit}R.npz') as f:
            a,b,c,d = f.values()
        mask = MASK.ravel()
        net = np.concatenate([a.ravel(),np.pad(b[:,mask],((0,0),(0,1))).ravel(),c,d[mask],[0.]])
        pack = clock()-start
        wire = ' '.join(str(v) for r in rows for v in r['spec'])+' '+' '.join(map(str,net))+' '+str(fit)
        lines = iter(subprocess.check_output([exe],input=wire.encode()).decode().splitlines())
        setup = []
        for rep in range(7):
            tag,ns = next(lines).split()
            assert tag=='setup'
            setup.append(int(ns))
            for pos in range(384):
                i,*trial = map(int,next(lines).split())
                rows[i]['runs'].append([fit,rep,pos,*trial])
        for row in rows:
            for arm in 'DR':
                *slots,table = next(lines).split()
                row['models'].append([fit,arm,list(map(int,slots)),table])
        assert next(lines,None) is None
        meta['fits'].append(dict(seed=fit,load_pack_ns=pack,bytes=net.nbytes,cache_setup_ns=setup))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'tasks.jsonl.gz','xt') as dst:
        for row in rows:
            print(json.dumps(row),file=dst)


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
