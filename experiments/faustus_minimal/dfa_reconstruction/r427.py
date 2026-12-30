"""Archive matched workload IDs, setup costs and full-grid byte checks."""
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np


def main(root,tmp,arms='CEPT',step=None,first_seed=None):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),affinity=cpu,
                revision=subprocess.getoutput('git rev-parse HEAD'),python=sys.version,
                numpy=np.__version__,gcc=subprocess.getoutput('g++ -dumpfullversion'),fits=[])
    meta["clock"]=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo")
    from r419 import split
    train = set(list(split())[:2048])
    grid = [(s,l,p) for s in range(1,36) for l in range(1,36)
            if s!=l for p in range(1,31)]
    pool = np.random.default_rng(42700).permutation([i for i,t in enumerate(grid) if t not in train])
    with (root/'runs.jsonl').open('x') as dst:
        for i in range(3):
            seed,fit = (first_seed or (42701 if step is None else 42901))+i,41911+i
            rng = np.random.default_rng(seed)
            if step is None:
                ids = np.array([rng.permutation(np.tile(rng.choice(pool,10000,replace=False),2))
                                for _ in range(8)])
            else:
                order = rng.permutation(pool)
                ids = np.array([rng.permutation(np.tile(order[j*step:j*step+10000],2))
                                for j in range(8)])
            rates = np.asarray(grid)[ids.ravel()][:,(np.arange(80)>=64).astype(int)]
            x = (rng.integers(100,size=rates.shape)<rates).astype('u1')
            x.tofile(tmp/'cachex')
            with gzip.open(f'results/r420/{fit}.bin.gz') as f:
                (tmp/'cacheref').write_bytes(f.read())
            raw = subprocess.check_output([tmp/'worker',f'results/r419/80-{fit}.txt',
                                           tmp/'cache',str(seed)],input=' '.join(map(str,ids.ravel())).encode())
            lines = iter(raw.decode().splitlines())
            meta['fits'].append(dict(seed=seed,fit=fit,convert_write_ns=int(next(lines))))
            for line in lines:
                rep,a,*vals = line.split()
                print(json.dumps([seed,int(rep),a,*map(int,vals)]),file=dst)
            traces = {}
            for a in arms:
                trace = np.array([np.fromfile(tmp/f'cache{a}trace{s}',dtype='u1').reshape(20000,3)
                                  for s in range(8)])
                key = a if a in 'QGWS' else 'X' if a in 'LFA' else 'T' if a=='T' else 'H'
                assert np.array_equal(traces.setdefault(key,trace),trace)
            np.savez_compressed(root/f'{seed}.npz',ids=ids,x=np.packbits(x,axis=1),**traces)
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
