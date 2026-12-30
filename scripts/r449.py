"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import check_trace, score

root, worker, teacher = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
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


from time import perf_counter_ns as clock
from r419 import pack, DecisionTreeRegressor, sklearn

meta['sklearn'] = sklearn.__version__
(root/'versions.json').write_text(json.dumps(meta,indent=2)+'\n')
src = Path('results/r448')
train = np.load('results/r419/specs.npy')[:2048].astype('<f8')
for j,seed in enumerate((44801,44805,44809)):
    with np.load(src/f'{seed}.npz') as f:
        x,tape = f['grid'],np.unpackbits(f['tape'],axis=1)
        base = {k:f[k] for k in ('P','T','Ptrace','Ttrace')}
        opt = f['opt']
    mask = x[:,0]<=3
    payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                       for i in range(0,len(x),250))
    rng = np.random.default_rng(seed+3000)
    data = dict(ix=np.flatnonzero(mask))
    grid = root/f'{seed}P.bin'
    fit = 41911+j
    for rep in range(3):
        nodes = {}
        for a in rng.permutation(list('PHGS')):
            path = root/f'{seed}{a}.bin'
            txt = path.with_suffix('.txt')
            if a=='P':
                ns,peak = map(int,subprocess.check_output(
                    [worker,'p',grid,'-','-'],stderr=subprocess.STDOUT).split())
                assert grid.read_bytes()==(src/grid.name).read_bytes()
                row = [0,0,0,ns]
            else:
                start = clock()
                z = train if a=='H' else np.random.default_rng(44901+j).uniform(
                    [1,1,1],[3 if a=='S' else 35,35,30],(256,3))
                y = np.frombuffer(subprocess.check_output([teacher],input=z.tobytes()),
                                  'u1').reshape(len(z),158)
                labeled = clock()
                model = DecisionTreeRegressor(random_state=fit,min_samples_leaf=2).fit(z,y)
                fitted = clock()
                nodes[a] = model.tree_.node_count
                txt.write_text(pack(model.tree_)+'\n')
                packed = clock()
                ns,peak = map(int,subprocess.check_output(
                    [worker,'t',path,txt,'-'],stderr=subprocess.STDOUT).split())
                row = [labeled-start,fitted-labeled,packed-fitted,ns]
                if a=='H':
                    assert np.array_equal(y,np.load('results/r419/labels80.npy'))
                    assert txt.read_bytes()==Path(f'results/r419/80-{fit}.txt').read_bytes()
                else:
                    for k,v in [('x',z),('y',y),('policy',np.rint(model.predict(x[mask])).astype('u1'))]:
                        assert np.array_equal(data.setdefault(a+k,v),v)
            print(json.dumps([seed,rep,a.lower(),*row,path.stat().st_size]),file=log,flush=True)
        for a in rng.permutation(list('THGS')):
            key = 'H' if a=='T' else a
            tree = root/f'{seed}{key}.bin'
            proc = subprocess.run([worker,'T' if a=='T' else 'H',tree if a=='T' else grid,
                                   str(nodes[key]),tree],input=payload,capture_output=True)
            assert proc.returncode==0,proc.stderr
            print(json.dumps([seed,rep,a,*map(int,proc.stderr.split())]),file=log,flush=True)
            raw = np.frombuffer(proc.stdout,'u1').reshape(1280,40250)
            pol = raw[:,:39500].reshape(-1,158)
            tr = raw[:,39500:].reshape(-1,3)
            if a=='T':
                assert np.array_equal(pol,base['T']) and np.array_equal(tr,base['Ttrace'])
                continue
            assert np.array_equal(pol[~mask],base['P'][~mask])
            assert np.array_equal(tr[~mask],base['Ptrace'][~mask])
            assert np.array_equal(pol[mask],base['T'][mask] if a=='H' else data[a+'policy'])
            if a=='H':
                assert np.array_equal(tr[mask],base['Ttrace'][mask])
            else:
                assert np.array_equal(data.setdefault(a+'trace',tr[mask]),tr[mask])
    for a in 'SG':
        check_trace(data[a+'policy'],np.arange(mask.sum()),tape[mask],data[a+'trace'])
        data[a+'gap'] = score(x[mask],data[a+'policy'])-opt[mask]
        assert data[a+'gap'].min()>-1e-9
    np.savez_compressed(root/f'{seed}.npz',**data)
log.close()
