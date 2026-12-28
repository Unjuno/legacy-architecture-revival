"""Isolated native deployment, with reference work in separate processes."""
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
previous = {(s,r,a):v[-1] for s,r,k,a,*v in map(json.loads,(src/'runs.jsonl').read_text().splitlines())
            if k==9412}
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
            for a in rng.permutation(list('AU')):
                files[h].seek(0)
                with TemporaryFile() as out:
                    cmd = [worker,'H',grid,nodes[a],tmp/a,str(h)]
                    proc = subprocess.run(cmd,stdin=files[h],stdout=out,stderr=subprocess.PIPE,check=True)
                    out.seek(0)
                    raw = out.read()
                digest = sha256(raw).hexdigest()
                assert digests.setdefault((a,h),digest)==digest
                if h==2:
                    assert digest==previous[seed,rep,a]
                if not rep:
                    buf = np.frombuffer(raw,'u1').reshape(320*h,40250)
                    pol = buf[:,:39500].reshape(-1,158)
                    trace = buf[:,39500:].reshape(-1,3)
                    for key,ix in [(a,masks[h]),(h,~masks[h])]:
                        part = sha256(pol[ix].tobytes()+trace[ix].tobytes()).hexdigest()
                        assert digests.setdefault(key,part)==part
                print(json.dumps([seed,rep,int(h),a,*map(int,proc.stderr.split()),
                                  digest,digests[a],digests[h]]),file=log,flush=True)
    for file in files.values():
        file.close()
log.close()
