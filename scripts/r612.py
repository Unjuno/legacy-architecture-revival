"""Inject reversible edge edits into the R610 four-stream worker."""
import gzip
import json
import multiprocessing as mp
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now
import numpy as np
import scipy
from r610 import measure, streams, load_db, digest, memory, sequence

arms = ['repair','rebuild','memo']
seeds = range(61201,61213)


def cuts(graph,seed):
    rng = random.Random(-seed)
    nodes = rng.sample(sorted(u for u,v in graph.items() if v),1024)
    records = []
    for u in nodes:
        parents = graph[u]
        i = rng.randrange(len(parents))
        records.append((u,parents,i))
    return [[],records[:512],records[512:],[]]


def intervention(schedule,repair,remove_batch=None):
    def apply(j,engine,graph):
        start = now()
        restores = schedule[j-1] if j else []
        for u,parents,i in restores:
            graph[u] = parents
        for u,parents,i in schedule[j]:
            graph[u] = parents[:i]+parents[i+1:]
        changed = now()
        if repair:
            for u,parents,i in restores:
                engine.children[parents[i]].append(u)
            if remove_batch is None:
                for u,parents,i in schedule[j]:
                    engine.children[parents[i]].remove(u)
            else:
                remove_batch(engine.children,schedule[j])
        return [changed-start,now()-changed]
    return apply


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
            schedule = cuts(graph,seed)
            row = dict(seed=seed)
            for arm in random.Random(seed).sample(arms,3):
                recv,send = ctx.Pipe(False)
                args = ('memo' if arm=='memo' else 'sets',lemmas,graph,inputs,send,
                        arm=='rebuild',intervention(schedule,arm=='repair'))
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
