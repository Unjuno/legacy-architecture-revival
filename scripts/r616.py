"""Transfer the R615 local deletion heuristic to complete R612 streams."""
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
from r612 import intervention, streams, load_db, digest, measure, memory, sequence
from r615 import pools,execute

seeds = range(61601,61613)
arms = ['stump','local']


def schedule(bins,seed):
    k = 64+128*((seed-61601)%4)
    rng = random.Random(-seed)
    low,high = [[(u,ps,rng.choice(indices)) for u,ps,indices in rng.sample(pool,2*n)]
                for pool,n in zip(bins,[512-k,k])]
    edits = [low[:512-k]+high[:k],low[512-k:]+high[k:]]
    for changes in edits:
        rng.shuffle(changes)
    return k,[[],*edits,[]]


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = load_db(archive)
    keys = sorted(lemmas)
    bins = pools(graph)[1]
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                extract_parse_ns=prep,parent_kib=memory(),versions=sequence,stump=259)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ctx = mp.get_context('fork')
    with gzip.open(root/'runs.jsonl.gz','xt') as f:
        for seed in seeds:
            inputs = streams(keys,seed)
            k,edits = schedule(bins,seed)
            row = dict(seed=seed,hub=k)
            for arm in random.Random(seed).sample(arms,2):
                def remove(children,changes,method=arm):
                    if changes:
                        execute(children,changes,method,dict(stump=259))
                recv,send = ctx.Pipe(False)
                args = ('sets',lemmas,graph,inputs,send,False,intervention(edits,True,remove))
                p = ctx.Process(target=measure,args=args)
                p.start()
                send.close()
                row[arm],outputs = recv.recv()
                p.join()
                assert p.exitcode==0
                out = [[b.hex() for b in group] for group in outputs]
                assert row.setdefault('output',out)==out
            print(json.dumps(row),file=f,flush=True)
            print(seed,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
