"""Retain the learned model and the classical cache across matched sessions."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r439 import predict, quantize, score, check_trace, verdict

N = 20000
SEEDS = range(44001,44004)


def inputs(seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    x = rng.uniform([1,1,1],[35,35,30],(4*N,3))
    rates = x[:,(np.arange(80)>=64).astype(int)]
    return x,(rng.random(rates.shape)<rates/100).astype('u1')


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
            x,tape = inputs(seed)
            proc = subprocess.run([worker,str(seed),f'results/r419/80-{seed-2090}.txt'],
                                  input=x.tobytes()+tape.tobytes(),capture_output=True,check=True)
            src = io.BytesIO(proc.stdout)
            data = dict(grid=x,tape=np.packbits(tape,axis=1),
                        opt=np.frombuffer(src.read(4*N*8),'<f8'))
            for a in 'ALT':
                data[a] = np.frombuffer(src.read(4*N*158),'u1').reshape(-1,158)
            data['projected'] = np.frombuffer(src.read(4*N*8),'<f8')
            for line in proc.stderr.decode().splitlines():
                r,a,s,u,t,c = line.split()
                v = np.frombuffer(src.read(N*3),'u1').reshape(N,3)
                name = ('L' if a=='C' else a)+s
                assert np.array_equal(data.setdefault(name,v),v)
                print(json.dumps([seed,int(r),a,int(s),int(u),int(t),int(c)]),file=log)
            assert not src.read()
            np.savez_compressed(root/f'{seed}.npz',**data)
