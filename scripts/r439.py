"""Paired frozen CART and untrained controls on continuous streams."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r435 import quantize, score, verdict
from r431 import check_trace

SEEDS = range(43901,43904)
SIZES = (20000,5000)


def inputs(seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    grids = [rng.uniform(lo,hi,(n,3)) for n,lo,hi in
             zip(SIZES,([1,1,1],[3,1,20]),([35,35,30],[5,5,30]))]
    for x in grids:
        rates = x[:,(np.arange(80)>=64).astype(int)]
        yield x,(rng.random(rates.shape)<rates/100).astype('u1')


def collect(root,worker):
    root.mkdir()
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0,{cpu})
    meta = dict(affinity=cpu,python=sys.version,numpy=np.__version__,
                cpu=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
                clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
                revision=subprocess.getoutput('git rev-parse HEAD'),
                gcc=subprocess.getoutput('g++ -dumpfullversion'))
    (root/'meta.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (root/'runs.jsonl').open('x') as log:
        for seed in SEEDS:
            payload = b''.join(v.tobytes() for pair in inputs(seed) for v in pair)
            proc = subprocess.run([worker,str(seed),f'results/r419/80-{seed-1990}.txt'],
                                  input=payload,capture_output=True,check=True)
            src = io.BytesIO(proc.stdout)
            timings = iter(proc.stderr.decode().splitlines())
            for x,tape in inputs(seed):
                n = len(x)
                data = dict(grid=x,tape=np.packbits(tape,axis=1),
                            opt=np.frombuffer(src.read(n*8),'<f8'),
                            projected=np.frombuffer(src.read(n*8),'<f8'))
                for _ in range(20):
                    size,r,a,u,t,c = next(timings).split()
                    assert int(size)==n
                    for name,width in [(a,158),(a+'_trace',3)]:
                        v = np.frombuffer(src.read(n*width),'u1').reshape(n,width)
                        assert np.array_equal(data.setdefault(name,v),v)
                    print(json.dumps([seed,n,int(r),a,int(u),int(t),int(c)]),file=log)
                np.savez_compressed(root/f'{seed}-{n}.npz',**data)
            assert not src.read() and not list(timings)
