"""Balanced panel-cache ablation using the R314 adaptive pipeline."""
from itertools import permutations
import json
import multiprocessing as mp
import os
from pathlib import Path
import resource
import subprocess
import sys

import numpy as np
from r313 import EXTRA, exclusions, five_targets, m
from r314 import worker


def main(root,so,uncached):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    seen = exclusions()
    for path in (*EXTRA,'r313/tasks'):
        with open('results/'+path+'.jsonl') as src:
            seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
    meta = dict(cpu=m.cpu_model_name(),python=sys.version,affinity=cpu,numpy=np.__version__,
                compiler=subprocess.getoutput('g++ -dumpfullversion'),excluded=len(seen),
                revision=subprocess.getoutput('git rev-parse HEAD'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2))
    ctx = mp.get_context('fork')
    with (root/'runs.jsonl').open('x') as dst, (root/'tasks.jsonl').open('x') as tasks:
        for block in range(31501,31504):
            stream = five_targets(block,seen)
            for i,order in enumerate(permutations('NPF')):
                group = [dict(key=block*1000+i*64+j,gold=next(stream)) for j in range(64)]
                pair = dict(order=''.join(order))
                outputs = []
                for arm in order:
                    args = ('F' if arm=='F' else 'P',uncached if arm=='N' else so,group,True)
                    with ctx.Pool(1) as proc:
                        pair[arm],raw,details = proc.apply(worker,args)
                    outputs.append((raw,details))
                    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
                    assert usage.ru_utime+usage.ru_stime<600
                assert outputs[0]==outputs[1]==outputs[2]
                for row,detail in zip(group,details,strict=True):
                    print(json.dumps(dict(**row,**detail)),file=tasks)
                print(json.dumps(pair),file=dst,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]),*sys.argv[2:])
