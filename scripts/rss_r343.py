"""Fresh exec per policy and seed, no inherited corpus in the measured process."""
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import sys


def peak_kib():
    with open('/proc/self/status') as f:
        return int(next(line for line in f if line.startswith('VmHWM:')).split()[1])


def worker(so, arm):
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
    from r339 import setup, task
    imports = peak_kib()
    _, lib = setup(so, cpu, True)
    built = peak_kib()
    for line in sys.stdin:
        key,gold = json.loads(line)
        r = task(lib,key,gold,None,True,policies=arm)[arm]
        print(json.dumps([r[k] for k in ('trace','model','labels')]))
    print(json.dumps(dict(imports=imports,index=built,full=peak_kib(),cpu=cpu)))


def audit(root, so):
    blocks = [[],[],[]]
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        for i,line in enumerate(f):
            if i%1024 < 64:
                blocks[i//1024].append(json.loads(line))
    report = []
    for j,rows in enumerate(blocks):
        seed = 34301+j
        assert len(rows)==64
        inputs = ''.join(json.dumps([r['key'],r['gold']])+'\n' for r in rows)
        for arm in random.Random(seed).sample('DTW',3):
            data = subprocess.check_output([sys.executable,__file__,'worker',so,arm],
                                           input=inputs,text=True)
            *paths,mem = map(json.loads,data.splitlines())
            assert paths==[[r[arm][k] for k in ('trace','model','labels')] for r in rows]
            assert mem['imports']<=mem['index']<=mem['full']
            report.append(dict(seed=seed,arm=arm,peak_kib=mem))
    with (root/'rss.json').open('x') as f:
        json.dump(report,f,indent=2)


if __name__=='__main__':
    if sys.argv[1]=='worker':
        worker(*sys.argv[2:])
    else:
        audit(Path(sys.argv[1]),sys.argv[2])
