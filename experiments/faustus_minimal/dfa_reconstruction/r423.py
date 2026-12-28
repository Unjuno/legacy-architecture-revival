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
    meta["clock"]=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo")
    with gzip.open("results/r422/dictionary16.gz") as f:
        (tmp/"cacheS").write_bytes(f.read())
    with (root/'runs.jsonl').open('x') as dst:
        for seed in range(42101,42104):
            with np.load(f'results/r421/{seed}.npz') as f:
                streams = f['ids'].tolist()
            raw = subprocess.check_output([tmp/'worker',str((tmp/"cacheS").stat().st_size),tmp/'cache',str(seed)],
                                          input=' '.join(str(i) for s in streams for i in s).encode())
            lines = iter(raw.decode().splitlines())
            for a in "PB":
                arm,size,build,write = next(lines).split()
                buf = (tmp/("cache"+a)).read_bytes()
                assert arm==a and len(buf)==int(size)
                archive=root/(a+".gz")
                if seed==42101:
                    with gzip.open(archive,"xb") as f:
                        f.write(buf)
                with gzip.open(archive) as f:
                    assert f.read()==buf
                meta["fits"].append(dict(seed=seed,arm=a,size=int(size),build=int(build),write=int(write)))
            for line in lines:
                rep,idx,a,setup,ns = line.split()
                print(json.dumps([seed,int(rep),int(idx),a,int(setup),int(ns)]),file=dst)
            (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
