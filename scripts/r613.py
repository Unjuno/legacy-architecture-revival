"""WordNet reverse maintenance under targeted and uniform edge removal."""
from collections import Counter, defaultdict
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
from r612 import cuts, intervention, streams, load_db, digest, measure, memory, sequence

seeds = range(61301,61309)
arms = ['list','group','rebuild']
regimes = ['uniform','hub']


def hub_cuts(graph,seed):
    degree = Counter(p for parents in graph.values() for p in parents)
    top = set(sorted(degree,key=lambda p:(-degree[p],p))[:10])
    options = {u:[i for i,p in enumerate(parents) if p in top]
               for u,parents in graph.items() if top.intersection(parents)}
    rng = random.Random(-seed)
    records = [(u,graph[u],rng.choice(options[u])) for u in rng.sample(sorted(options),1024)]
    return [[],records[:512],records[512:],[]]


def grouped(children,changes):
    # Each child occurs at most once in the edit batch. Duplicate edges may exist.
    requests = defaultdict(set)
    for u,parents,i in changes:
        pending = requests[parents[i]]
        if u in pending:
            raise ValueError('repeated request')
        pending.add(u)
    for p,pending in requests.items():
        remaining = []
        for u in children[p]:
            if u in pending:
                pending.remove(u)
            else:
                remaining.append(u)
        if pending:
            raise ValueError('missing reverse edge')
        children[p] = remaining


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
            schedules = dict(uniform=cuts(graph,seed),hub=hub_cuts(graph,seed))
            row = dict(seed=seed,uniform={},hub={})
            order = [(r,a) for r in regimes for a in arms]
            random.Random(seed).shuffle(order)
            for regime,arm in order:
                recv,send = ctx.Pipe(False)
                edit = intervention(schedules[regime],arm!='rebuild',grouped if arm=='group' else None)
                args = ('sets',lemmas,graph,inputs,send,arm=='rebuild',edit)
                p = ctx.Process(target=measure,args=args)
                p.start()
                send.close()
                row[regime][arm],outputs = recv.recv()
                p.join()
                assert p.exitcode==0
                out = [[b.hex() for b in group] for group in outputs]
                assert row[regime].setdefault('output',out)==out
            print(json.dumps(row),file=f,flush=True)
            print(seed,flush=True)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
