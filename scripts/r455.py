"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import check_trace, score

root, tools = map(Path,sys.argv[1:3])
stage = sys.argv[3] if len(sys.argv)>3 else 'original'
test_seed,count,arms = dict(original=(45500,32,'IB'),dev=(45600,12,'IBCDEL'),
                            confirm=(45650,32,'IB'))[stage]
if stage=='confirm':
    arms += json.loads((root.parent/'dev/summary.json').read_text())['winner']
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


rng = np.random.default_rng(test_seed)
x = rng.uniform([1,1,1],[3,35,30],(80000,3))
rates = x[:,(np.arange(80)>=64).astype(int)]
tape = (rng.random(rates.shape)<rates/100).astype('u1')
payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                   for i in range(0,len(x),250))
np.savez_compressed(root/'test.npz',x=x,tape=np.packbits(tape,axis=1))

shapes = dict(B=(8,4,8),C=(16,2,8),D=(8,2,16),E=(4,8,8))
cells = {a:np.indices(b).reshape(3,-1).T for a,b in shapes.items()}
state = 45550
for sample in range(test_seed+1,test_seed+count+1):
    rng = np.random.default_rng(sample)
    jitter = rng.random((256,3))
    order = rng.permutation(256)
    for a in arms:
        start = clock()
        if a=='I':
            unit = jitter
        elif a=='L':
            strata = np.column_stack([rng.permutation(256) for _ in range(3)])
            unit = (strata+jitter)/256
        else:
            unit = (cells[a]+jitter)/shapes[a]
        z = 1+unit[order]*[2,34,29]
        drawn = clock()
        y = teach(z)
        labeled = clock()
        model = DecisionTreeRegressor(random_state=state,min_samples_leaf=2).fit(z,y)
        fit_ns = clock()-labeled
        text = (pack(model.tree_)+'\n').encode()
        tree = sha256(text).hexdigest()
        path = root/f'{tree}.txt'
        if not path.exists():
            path.write_bytes(text)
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

        assert not np.isin(x[:,0],z[:,0]).any()
        np.savez_compressed(root/f'{sample}{a}.npz',x=z,y=y)
        print(json.dumps([sample,state,a,tree,digest,fit_ns,drawn-start,labeled-drawn,
                          binary.stat().st_size]),file=log,flush=True)
log.close()
