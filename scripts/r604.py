"""Byte-indexed WordNet reachability on the R603 worker boundary."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys

import numpy as np
import scipy
from r602 import digest, terms
from r603 import worker

arms = ['shared','compiled','eager','lazy']


def compact(lemmas,graph,arm):
    flags = {lemmas[w][0]:16>>i for i,w in enumerate(terms)}
    last = -1
    for offset in graph:
        slot = int(offset) >> 5
        if slot<=last:
            raise ValueError('noun offsets not uniquely ordered at 32-byte granularity')
        last = slot
    data = bytearray([255])*(last+1)

    def visit(u):
        slot = int(u) >> 5
        value = data[slot]
        if value==255:
            value = flags.get(u,0)
            for parent in graph[u]:
                value |= visit(parent)
            data[slot] = value
        return value

    if arm=='eager':
        for u in graph:
            visit(u)

    def query(word):
        result = 0
        for u in lemmas[word]:
            result |= visit(u)
        return result
    query.statistics = lambda: dict(payload_bytes=len(data),filled=len(data)-data.count(255))
    return query


def run(root,archive):
    root.mkdir()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    meta = dict(revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,archive=digest,cpu=list(os.sched_getaffinity(0)),
                hardware=subprocess.getoutput("grep -m2 -E 'model name|MHz' /proc/cpuinfo"))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as f:
        for seed in range(60301,60309):
            row = dict(seed=seed)
            for arm in random.Random(seed+604).sample(arms,4):
                record = json.loads(subprocess.check_output([sys.executable,__file__,str(root),
                                                             str(archive),str(seed),arm]))
                if 'output' not in row:
                    row['output'] = record['output']
                assert record.pop('output')==row['output']
                row[arm] = record
            print(json.dumps(row),file=f,flush=True)


if __name__=='__main__':
    root,archive = map(Path,sys.argv[1:3])
    if len(sys.argv)==5:
        arm = sys.argv[4]
        worker(archive,int(sys.argv[3]),arm,compact if arm in ('lazy','eager') else None)
    else:
        run(root,archive)
