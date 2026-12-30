"""Archive matched workload IDs, setup costs and full-grid byte checks."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import numpy as np


def main(root,tmp):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),affinity=cpu,
                revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,gcc=subprocess.getoutput('g++ -dumpfullversion'),fits=[])
    with (root/'runs.jsonl').open('x') as dst:
        for seed in range(42101,42104):
            rng = random.Random(seed)
            grid = list(range(35700))
            rng.shuffle(grid)
            streams = []
            for pct in (5,25,50,90):
                ids = grid[:300*pct]
                stream = ids+rng.choices(ids,k=30000-len(ids))
                rng.shuffle(stream)
                streams.append(stream)
            np.savez_compressed(root/f'{seed}.npz',ids=np.array(streams,np.uint16))
            fit = seed-190
            raw = subprocess.check_output([tmp/'worker',f'results/r419/80-{fit}.txt',tmp/'cache',str(seed)],
                                          input=' '.join(str(i) for s in streams for i in s).encode())
            lines = iter(raw.decode().splitlines())
            compute,write,convert,pack,size = map(int,next(lines).split())
            with gzip.open(f'results/r420/{fit}.bin.gz') as f:
                expected = np.frombuffer(f.read(),np.uint8).reshape(35700,2,158)
            for j,name in enumerate(('dp','pred')):
                assert (tmp/f'cache.{name}').read_bytes()==expected[:,j].tobytes()
            assert (tmp/'cache.tree').stat().st_size==size
            meta['fits'].append(dict(fit=fit,seed=seed,compute=compute,write=write,
                                     convert=convert,pack=pack,tree_bytes=size))
            for line in lines:
                rep,idx,a,setup,ns = line.split()
                print(json.dumps([seed,int(rep),int(idx),a,int(setup),int(ns)]),file=dst)
            (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
