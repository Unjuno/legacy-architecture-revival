"""Measure matched cumulative construction curves."""
import gzip
from itertools import product
import json
import os
from pathlib import Path
import random
import subprocess
import sys


def main(root,exe):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),affinity=cpu,
                revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with gzip.open(root/'runs.jsonl.gz','xt') as dst:
        for seed in range(42001,42004):
            grid = [(s,l,p) for s,l,p in product(range(1,36),range(1,36),range(1,31)) if s!=l]
            random.Random(seed).shuffle(grid)
            fit = seed-90
            wire = ' '.join(str(v) for t in grid for v in t).encode()
            path = root/f'{fit}.bin'
            raw = subprocess.check_output([exe,f'results/r419/80-{fit}.txt',path,str(seed)],input=wire)
            for line in raw.decode().splitlines():
                rep,job,n,setup,pop,online = line.split()
                print(json.dumps([seed,fit,int(rep),job,int(n),int(setup),int(pop),int(online)]),file=dst)


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
