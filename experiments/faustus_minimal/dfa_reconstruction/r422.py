"""Archive matched workload IDs, setup costs and full-grid byte checks."""
import gzip
import json
import os
from pathlib import Path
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
            with np.load(f'results/r421/{seed}.npz') as f:
                streams = f['ids'].tolist()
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
            dictionaries = {}
            for w in (8,16,32,158):
                width,length,build,write_dict = map(int,next(lines).split())
                buf = (tmp/f'cache{w}').read_bytes()
                assert w==width and len(buf)==length
                archive = root/f'dictionary{w}.gz'
                if seed==42101:
                    with gzip.open(archive,'xb') as f:
                        f.write(buf)
                with gzip.open(archive) as f:
                    assert f.read()==buf
                dictionaries[w] = dict(size=length,build=build,write=write_dict)
            meta['fits'].append(dict(fit=fit,seed=seed,compute=compute,write=write,
                                     convert=convert,pack=pack,tree_bytes=size,dictionaries=dictionaries))
            for line in lines:
                rep,idx,a,setup,ns = line.split()
                print(json.dumps([seed,int(rep),int(idx),a,int(setup),int(ns)]),file=dst)
            (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
