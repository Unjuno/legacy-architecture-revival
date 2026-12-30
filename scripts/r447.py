"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import check_trace, score

root, worker, checker = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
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


src = Path('results/r446')
ref = np.frombuffer(subprocess.check_output([checker]),
                    dtype=[('policy','u1',158),('opt','<f8')])['policy']
for j,seed in enumerate((44601,44605,44609)):
    model = Path(f'results/r419/80-{41911+j}.txt')
    nodes = model.read_text().splitlines()[0]
    rng = np.random.default_rng(seed+2000)
    with np.load(src/f'{seed}.npz') as f:
        x,tape = f['grid'],np.unpackbits(f['tape'],axis=1)
        base = {k:f[k] for k in ('P','T','Ptrace','Ttrace')}
        opt = f['opt']
    mask = x[:,0]<=3
    late = x[mask,1]
    index = np.where(late<=4,0,np.where(late<=17,1,2))*59+np.floor(
        x[mask,2]*2+.5).astype(int)-2
    assert np.all((index>=0)&(index<177))
    payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                       for i in range(0,len(x),250))
    data = dict(ix=np.flatnonzero(mask))
    tree = root/f'{seed}T.bin'
    for rep in range(3):
        for a in [*rng.permutation(list('pt')),*rng.permutation(list('PTHC'))]:
            path = tree if a.upper()=='T' else root/f'{seed}P.bin'
            builder = a.islower()
            proc = subprocess.run([worker,a,path,model if builder else nodes,tree],
                                  input=b'' if builder else payload,capture_output=True)
            assert proc.returncode==0,proc.stderr
            print(json.dumps([seed,rep,a,*map(int,proc.stderr.split())]),file=log,flush=True)
            if builder:
                assert path.read_bytes()==(src/path.name).read_bytes()
                continue
            raw = np.frombuffer(proc.stdout,'u1').reshape(1280,40250)
            pol = raw[:,:39500].reshape(-1,158)
            tr = raw[:,39500:].reshape(-1,3)
            if a in 'PT':
                assert np.array_equal(pol,base[a]) and np.array_equal(tr,base[a+'trace'])
                continue
            assert np.array_equal(pol[~mask],base['P'][~mask])
            assert np.array_equal(tr[~mask],base['Ptrace'][~mask])
            assert np.array_equal(pol[mask],base['T'][mask] if a=='H' else ref[index])
            for name,arr in [(a,pol[mask]),(a+'trace',tr[mask])]:
                assert np.array_equal(data.setdefault(name,arr),arr)
    for a in 'HC':
        check_trace(data[a],np.arange(mask.sum()),tape[mask],data[a+'trace'])
        data[a+'gap'] = score(x[mask],data[a])-opt[mask]
        assert data[a+'gap'].min()>-1e-9
    np.savez_compressed(root/f'{seed}.npz',**data)
log.close()
