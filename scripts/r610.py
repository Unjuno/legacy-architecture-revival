"""One WordNet reverse index, four independent R608 online streams."""
import gzip
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now, thread_time_ns as cpu

import numpy as np
import scipy
from r608 import Memo, Reverse, Sets, digest, load_db, memory, plan, sequence

seeds = range(61001,61013)
methods = dict(sets=Sets,patch=Reverse,memo=Memo)


def streams(keys,seed):
    return [plan(keys,10*seed+j,4096,'online') for j in range(4)]


def measure(arm,lemmas,graph,inputs,pipe,rebuild=False,edits=None,engine_type=None):
    snapshots = [memory()]
    start_cpu = cpu()
    start = now()
    engine = (engine_type or methods[arm])(lemmas,graph)
    decode = getattr(engine,"decode",None)
    setup = [now()-start,cpu()-start_cpu]
    snapshots.append(memory())
    times,outputs = [],[]
    edit_times = []
    for j,batches in enumerate(inputs):
        start_cpu = cpu()
        start = now()
        if edits:
            edit_times.append(edits(j,engine,graph))
        if rebuild and j:
            del engine
            engine = (engine_type or methods[arm])(lemmas,graph)
        updates = 0
        answers = []
        for targets,words in batches:
            tick = now()
            engine.update(targets,arm=='patch')
            updates += now()-tick
            if decode is None:
                answers.append(bytes(map(engine.query,words)))
            else:
                answers.append(decode(bytes(map(engine.query,words))))
        # Keep only the target-independent reverse index.
        if engine_type is not None:
            engine.clear_targets()
        elif arm=='memo':
            engine.cache.clear()
            engine.flags.clear()
        else:
            engine.previous = []
            engine.flags.clear()
            if arm=='sets':
                engine.groups.clear()
        times.append([updates,now()-start,cpu()-start_cpu])
        snapshots.append(memory())
        outputs.append(answers)
    record = dict(setup=setup,times=times,kib=snapshots)
    if edits:
        record['edit_ns'] = edit_times
    pipe.send((record,outputs))
    pipe.close()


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
            inputs = streams(keys,seed)
            row = dict(seed=seed)
            reference = None
            for arm in random.Random(seed).sample(list(methods),3):
                recv,send = ctx.Pipe(False)
                p = ctx.Process(target=measure,args=(arm,lemmas,graph,inputs,send))
                p.start()
                send.close()
                row[arm],outputs = recv.recv()
                p.join()
                assert p.exitcode==0
                if reference is None:
                    reference = outputs
                assert outputs==reference
            row['output'] = [[b.hex() for b in group] for group in reference]
            print(json.dumps(row),file=f,flush=True)
            print(seed,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
