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
assets = (45001,45005,45009)
for block,seed in enumerate((45201,45217,45233)):
    x,tape = (np.concatenate(parts) for parts in zip(*(inputs(seed+i) for i in range(16))))
    low = x[:,0]<=3
    payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                       for i in range(0,len(x),250))
    with np.load(f'results/r452/{seed}.npz') as f:
        prior = {k:f[k] for k in f.files if k[0] in 'SL'}
    for asset in assets:
        data = {}
        for a in 'SL':
            tree = src/f'{asset}{a}.bin'
            nodes = tree.with_suffix('.txt').read_text().splitlines()[0]
            grid = src/f'{asset}P.bin'
            cmd = [worker,'H' if a=='S' else 'T',grid if a=='S' else tree,nodes,tree]
            proc = subprocess.run(cmd,input=payload,capture_output=True)
            assert proc.returncode==0,proc.stderr
            digest = sha256(proc.stdout).hexdigest()
            print(json.dumps([seed,asset,a,*map(int,proc.stderr.split()),digest]),file=log,flush=True)
            raw = np.frombuffer(proc.stdout,'u1').reshape(5120,40250)
            pol = raw[:,:39500].reshape(-1,158)
            trace = raw[:,39500:].reshape(-1,3)
            diag = asset==assets[block]
            if diag:
                assert digest==prior[a+'digest'].item()
                assert np.array_equal(trace,prior[a+'trace'])
            if a=='S':
                assert np.array_equal(trace[~low],prior['Strace'][~low])
            ix = np.arange(len(x)) if a=='L' or diag else np.flatnonzero(low)
            values = []
            for start in range(0,len(ix),80000):
                ids = ix[start:start+80000]
                check_trace(pol[ids],np.arange(len(ids)),tape[ids],trace[ids])
                record = np.empty(len(ids),dtype=[('x','<f8',3),('policy','u1',158)])
                record['x'],record['policy'] = x[ids],pol[ids]
                v = np.frombuffer(subprocess.check_output([evaluator],input=record.tobytes()),'<f8')
                assert len(v)==len(ids) and np.isfinite(v).all()
                assert np.max(abs(v[::500]-score(x[ids[::500]],pol[ids[::500]])))<1e-9
                values.append(v)
            expected = np.concatenate(values)
            if diag:
                assert np.array_equal(expected,prior[a+'expected'])
            else:
                for key,v in [('trace',trace[ix]),('expected',expected)]:
                    data[a+key] = v
            del raw,pol,trace,proc
        if data:
            np.savez_compressed(root/f'{seed}-{asset}.npz',**data)
log.close()
