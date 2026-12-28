"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import check_trace, score

root, tools = map(Path,sys.argv[1:])
root.mkdir()
cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0, {cpu})
from r419 import pack, DecisionTreeRegressor, sklearn
from time import perf_counter_ns as clock
from hashlib import sha256
meta = dict(sklearn=sklearn.__version__,cpu=cpu, python=sys.version, numpy=np.__version__,
            revision=subprocess.getoutput('git rev-parse HEAD'),
            hardware=subprocess.getoutput("grep -m1 'model name' /proc/cpuinfo"),
            clock=subprocess.getoutput("grep -m1 MHz /proc/cpuinfo"),
            gcc=subprocess.getoutput('g++ -dumpfullversion'))
(root/'meta.json').write_text(json.dumps(meta, indent=2)+'\n')
log = (root/'runs.jsonl').open('x')


def teach(z):
    raw = subprocess.check_output([tools/'labels449'],input=z.tobytes())
    return np.frombuffer(raw,'u1').reshape(len(z),158)


rng = np.random.default_rng(45400)
x = rng.uniform([1,1,1],[3,35,30],(80000,3))
rates = x[:,(np.arange(80)>=64).astype(int)]
tape = (rng.random(rates.shape)<rates/100).astype('u1')
payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                   for i in range(0,len(x),250))
np.savez_compressed(root/'test.npz',x=x,tape=np.packbits(tape,axis=1))
with np.load('results/r451/grid.npz') as f:
    grid,labels = f['x'],f['y']
assert np.array_equal(teach(grid),labels)
states = [45021,45022,45023]
for i,sample in enumerate(states+list(range(45401,45413))):
    z = np.random.default_rng(sample).uniform([1,1,1],[3,35,30],(256,3))
    y = teach(z)
    assert not np.isin(x[:,0],z[:,0]).any()
    if sample in states:
        asset = 45001+4*i
        with np.load(f'results/r450/{asset}.npz') as f:
            assert np.array_equal(z,f['Sx']) and np.array_equal(y,f['Sy'])
    np.savez_compressed(root/f'{sample}.npz',x=z,y=y)
    for a in ('SL' if sample in states else 'S'):
        X,Y = (z,y) if a=='S' else (np.vstack((grid,z)),np.vstack((labels,y)))
        for state in states:
            start = clock()
            model = DecisionTreeRegressor(random_state=state,min_samples_leaf=2,
                max_leaf_nodes=2048 if a=='L' else None).fit(X,Y)
            fit_ns = clock()-start
            text = (pack(model.tree_)+'\n').encode()
            tree = sha256(text).hexdigest()
            path = root/f'{tree}.txt'
            if not path.exists():
                path.write_bytes(text)
            if sample==state:
                assert text==Path(f'results/r451/{asset}{a}.txt').read_bytes()
            binary = tools/'tree.bin'
            subprocess.run([tools/'r444','t',binary,path],capture_output=True,check=True)
            raw = subprocess.run([tools/'r444','T',binary,str(model.tree_.node_count)],
                                 input=payload,capture_output=True,check=True).stdout
            digest = sha256(raw).hexdigest()
            out = root/f'{digest}.npz'
            if not out.exists():
                buf = np.frombuffer(raw,'u1').reshape(320,40250)
                policy = buf[:,:39500].reshape(-1,158)
                trace = buf[:,39500:].reshape(-1,3)
                check_trace(policy,np.arange(len(x)),tape,trace)
                rec = np.empty(len(x),dtype=[('x','<f8',3),('policy','u1',158)])
                rec['x'],rec['policy'] = x,policy
                v = np.frombuffer(subprocess.check_output([tools/'score452'],input=rec.tobytes()),'<f8')
                assert len(v)==len(x) and np.isfinite(v).all()
                assert np.max(abs(v[::100]-score(x[::100],policy[::100])))<1e-9
                np.savez_compressed(out,trace=trace,expected=v)
            print(json.dumps([sample,state,a,tree,digest,fit_ns]),file=log,flush=True)
log.close()
