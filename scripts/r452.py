"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import check_trace, score, inputs

root, worker, evaluator = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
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

src = Path('results/r451')
for j,asset in enumerate((45001,45005,45009)):
    seed = 45201+16*j
    x,tape = (np.concatenate(parts) for parts in zip(*(inputs(seed+i) for i in range(16))))
    payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                       for i in range(0,len(x),250))
    rng = np.random.default_rng(seed+1000)
    data = {}
    for rep in range(5):
        for a in rng.permutation(list('SML')):
            tree = src/f'{asset}{a}.bin'
            nodes = tree.with_suffix('.txt').read_text().splitlines()[0]
            grid = src/f'{asset}P.bin'
            cmd = [worker,'H' if a=='S' else 'T',grid if a=='S' else tree,nodes,tree]
            proc = subprocess.run(cmd,input=payload,capture_output=True)
            assert proc.returncode==0,proc.stderr
            digest = sha256(proc.stdout).hexdigest()
            print(json.dumps([seed,rep,a,*map(int,proc.stderr.split()),digest]),file=log,flush=True)
            assert data.setdefault(a+'digest',digest)==digest
            if rep:
                continue
            raw = np.frombuffer(proc.stdout,'u1').reshape(5120,40250)
            pol = raw[:,:39500].reshape(-1,158)
            trace = raw[:,39500:].reshape(-1,3)
            values = []
            for start in range(0,len(x),80000):
                sl = slice(start,start+80000)
                check_trace(pol[sl],np.arange(80000),tape[sl],trace[sl])
                record = np.empty(80000,dtype=[('x','<f8',3),('policy','u1',158)])
                record['x'],record['policy'] = x[sl],pol[sl]
                result = subprocess.check_output([evaluator],input=record.tobytes())
                v = np.frombuffer(result,'<f8')
                assert len(v)==80000 and np.isfinite(v).all()
                ix = np.arange(start,start+80000,100)
                assert np.max(abs(v[::100]-score(x[ix],pol[ix])))<1e-9
                values.append(v)
            data[a+'trace'] = trace.copy()
            data[a+'expected'] = np.concatenate(values)
            del raw,pol,trace
    np.savez_compressed(root/f'{seed}.npz',**data)
log.close()
