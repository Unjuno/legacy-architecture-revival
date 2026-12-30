"""Independent online memoization check."""
import gzip
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import subprocess
import sys

import numpy as np
import scipy
from r608 import load_db, digest, memory, sequence, plan, measure, sizes

seeds = range(60901,60913)
controls = {256:'shared',4096:'sets'}


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = load_db(archive)
    keys = sorted(lemmas)
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                extract_parse_ns=prep,parent_kib=memory(),versions=sequence)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ctx = mp.get_context('fork')
    with gzip.open(root/'runs.jsonl.gz','xt') as f:
        for seed in seeds:
            rng = random.Random(-seed)
            for n in rng.sample(sizes,2):
                mode = "online"
                batches = plan(keys,seed,n,mode)
                row = dict(seed=seed,n=n,mode=mode)
                for arm in rng.sample([controls[n],"memo"],2):
                    recv,send = ctx.Pipe(False)
                    p = ctx.Process(target=measure,args=(arm,lemmas,graph,batches,send))
                    p.start()
                    send.close()
                    samples,first,last,out = recv.recv()
                    p.join()
                    assert p.exitcode==0
                    assert row.setdefault('output',out)==out
                    row[arm] = [samples,first,last]
                print(json.dumps(row),file=f,flush=True)
                print(seed,n,mode,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
