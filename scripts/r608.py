"""Compare online revisions with stable offline grouping on the same requests."""
from functools import lru_cache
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
from scipy.stats import t
from r602 import routes
from r607 import sequence, Reverse, Sets, load_db, digest, memory

seeds = range(60801,60809)
arms = ['shared','sets','patch','memo']
sizes = [256,4096]
schedules = ['online','grouped']


class Memo:
    def __init__(self,lemmas,graph):
        self.lemmas = lemmas
        self.graph = graph
        self.cache = {}

    def update(self,targets,patch):
        self.cache.clear()
        self.flags = {self.lemmas[w][0]:16>>i for i,w in enumerate(targets)}

    def visit(self,u):
        value = self.cache.get(u)
        if value is None:
            value = self.flags.get(u,0)
            for parent in self.graph[u]:
                value |= self.visit(parent)
            self.cache[u] = value
        return value

    def query(self,word):
        value = 0
        for u in self.lemmas[word]:
            value |= self.visit(u)
        return value


def plan(keys,seed,n,mode):
    rng = random.Random(seed)
    segments = [(tuple(v),rng.sample(keys,4096)[:n]) for v in sequence]
    if mode=='online':
        return segments
    grouped = {}
    for v,words in segments:
        grouped.setdefault(v,[]).extend(words)
    return list(grouped.items())


def measure(arm,lemmas,graph,batches,pipe):
    factory = dict(sets=Sets,patch=Reverse,memo=Memo)
    samples = []
    before = memory()
    for rep in range(3):
        start_cpu = cpu()
        start = now()
        index = factory[arm](lemmas,graph) if arm!='shared' else None
        built = now()
        outputs = []
        changes = 0
        for v,words in batches:
            tick = now()
            if index is None:
                query = routes(lemmas,graph,False,v)[0]['shared']
            else:
                index.update(v,arm=='patch')
                query = index.query
            changes += now()-tick
            outputs.append(bytes(map(query,words)))
        elapsed = now()-start
        samples.append([built-start,changes,elapsed,cpu()-start_cpu])
        del query,index
        if rep==0:
            reference = outputs
        assert outputs==reference
    pipe.send((samples,before,memory(),[b.hex() for b in reference]))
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
            rng = random.Random(-seed)
            for n,mode in rng.sample([(n,s) for n in sizes for s in schedules],4):
                batches = plan(keys,seed,n,mode)
                row = dict(seed=seed,n=n,mode=mode)
                for arm in rng.sample(arms,4):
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
