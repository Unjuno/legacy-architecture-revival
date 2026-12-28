"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from streams460 import retained_inputs

root, worker = Path(sys.argv[1]), sys.argv[2]
root.mkdir()
cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0, {cpu})
meta = dict(cpu=cpu, python=sys.version, numpy=np.__version__,
            revision=subprocess.getoutput('git rev-parse HEAD'),
            hardware=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
            clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
            gcc=subprocess.getoutput('g++ -dumpfullversion'))
(root/'meta.json').write_text(json.dumps(meta, indent=2)+'\n')
log = (root/'runs.jsonl').open('x')

from hashlib import sha256
from tempfile import TemporaryFile

src = Path('results/r460')
tmp = Path(worker).parent
grid = Path('results/r443/44001M.bin')
for seed in range(46001,46025):
    x,tape = retained_inputs(seed)
    nodes = {}
    digests = {}
    with TemporaryFile() as inp, TemporaryFile() as out:
        for i in range(0,len(x),250):
            inp.write(x[i:i+250].tobytes()+tape[i:i+250].tobytes())
        for a in 'AU':
            tree = src/f'{seed}{a}.txt'
            nodes[a] = tree.read_text().splitlines()[0]
            subprocess.run([worker,'t',tmp/a,tree,'-','1'],capture_output=True,check=True)
        rng = np.random.default_rng(seed+2000)
        for rep in range(3):
            for h in rng.permutation([1,2,4]):
                for a in rng.permutation(list('AU')):
                    inp.seek(0)
                    out.seek(0)
                    out.truncate()
                    cmd = [worker,'H',grid,nodes[a],tmp/a,str(h)]
                    proc = subprocess.run(cmd,stdin=inp,stdout=out,stderr=subprocess.PIPE,check=True)
                    assert out.tell()==80000*h*161
                    out.seek(0)
                    digest = sha256()
                    for j in range(1,h+1):
                        digest.update(out.read(80000*161))
                        if j!=3:
                            assert digests.setdefault((a,j),digest.hexdigest())==digest.hexdigest()
                    print(json.dumps([seed,rep,int(h),a,*map(int,proc.stderr.split()),
                                      digest.hexdigest()]),file=log,flush=True)
        with np.load(src/f'{seed}.npz') as f:
            for a in 'AU':
                assert digests[a,4]==f[a+'digest'].item()
log.close()
