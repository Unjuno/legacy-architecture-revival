"""Interleaved deployment diagnostic."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from background463 import workloads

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

src = Path('results/r462')
tmp = Path(worker).parent
grid = Path('results/r443/44001M.bin')
previous = {(s,r,h,a):v[-3:] for s,r,h,a,*v in map(json.loads,Path("results/r463/runs.jsonl").read_text().splitlines())}
for seed in range(46201,46225):
    nodes,files,masks,digests = {},{},{},{}
    for h,x,tape in workloads(seed):
        mask = x[:,0]<=3
        assert mask.sum()==9412 and len(x)==h*80000
        region = x[mask].tobytes()+tape[mask].tobytes()
        assert digests.setdefault('input',region)==region
        masks[h] = mask
        files[h] = TemporaryFile()
        for i in range(0,len(x),250):
            files[h].write(x[i:i+250].tobytes()+tape[i:i+250].tobytes())
    for a in 'AU':
        tree = src/f'{seed}{a}.txt'
        nodes[a] = tree.read_text().splitlines()[0]
        subprocess.run([worker,'t',tmp/a,tree,'-','1'],capture_output=True,check=True)
    rng = np.random.default_rng(seed+4000)
    for rep in range(3):
        for h in rng.permutation([1,2,4]):
            order = rng.permutation(list('AU'))
            files[h].seek(0)
            cmd = [tmp/'pair',grid,str(h)]
            for a in order:
                cmd.extend([nodes[a],tmp/a])
            with TemporaryFile() as out:
                proc = subprocess.run(cmd,stdin=files[h],stdout=out,stderr=subprocess.PIPE,check=True)
                out.seek(0)
                buf = np.frombuffer(out.read(),'u1').reshape(320*h,2,40250)
            times = proc.stderr.splitlines()
            assert len(times)==2
            for i,a in enumerate(order):
                hashes = previous[seed,rep,h,a]
                assert sha256(buf[:,i].tobytes()).hexdigest()==hashes[0]
                setup,service,bypass = map(int,times[i].split())
                print(json.dumps([seed,rep,int(h),a,setup,service,bypass,*hashes]),
                      file=log,flush=True)
    for file in files.values():
        file.close()
log.close()
