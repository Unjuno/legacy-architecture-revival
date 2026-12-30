"""Same five reachability tests, different output slot recurrence."""
import gzip
from itertools import islice, permutations
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import subprocess
import sys

import numpy as np
import scipy
from r618 import (Persistent, Sparse, intervention, streams, load_db, digest, measure,
                  memory, windows, pools, remove, schedule)

seeds = range(61901,61913)
modes = ['stable','churn']
engines = dict(cached=Persistent,sparse=Sparse)
orders = list(islice(permutations(range(5)),64))


def chunks(inputs,mode):
    result = []
    for batch in inputs:
        group = []
        for v,(_,words) in zip(windows,batch,strict=True):
            for i in range(64):
                order = orders[i if mode=='churn' else 0]
                group.append((tuple(v[j] for j in order),words[64*i:64*i+64]))
        result.append(group)
    return result


def run(root,archive,seeds=seeds,modes=modes,engines=engines):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    lemmas,graph,prep = load_db(archive)
    keys = sorted(lemmas)
    bins = pools(graph)[1]
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"),
                extract_parse_ns=prep,parent_kib=memory(),versions=windows,stump=259)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    ctx = mp.get_context('fork')
    with gzip.open(root/'runs.jsonl.gz','xt') as f:
        for seed in seeds:
            source = streams(keys,seed)
            inputs = {mode:chunks(source,mode) for mode in modes}
            k,edits = schedule(bins,seed)
            row = dict(seed=seed,hub=k,**{m:{} for m in modes})
            order = [(mode,a) for mode in modes for a in engines]
            random.Random(seed).shuffle(order)
            for mode,arm in order:
                recv,send = ctx.Pipe(False)
                args = (arm,lemmas,graph,inputs[mode],send,False,
                        intervention(edits,True,remove),engines[arm])
                p = ctx.Process(target=measure,args=args)
                p.start()
                send.close()
                row[mode][arm],outputs = recv.recv()
                p.join()
                assert p.exitcode==0
                out = [b''.join(group).hex() for group in outputs]
                assert row[mode].setdefault('output',out)==out
            print(json.dumps(row),file=f,flush=True)
            print(seed,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
