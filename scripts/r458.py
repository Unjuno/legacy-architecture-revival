"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import check_trace, score

root, tools = map(Path,sys.argv[1:3])
test_seed = 45700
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

from leaf457 import select,route
from r440 import inputs


def native(x,p):
    rec = np.empty(len(x),dtype=[('x','<f8',3),('policy','u1',158)])
    rec['x'],rec['policy'] = x,p
    raw = subprocess.check_output([tools/'score452'],input=rec.tobytes())
    return np.frombuffer(raw,'<f8').copy()


for s in range(45651,45683):
    with np.load(f'results/r456/confirm/{s}B.npz') as f:
        lines = Path(f'results/r457/{s}A.txt').read_text().splitlines()
        trees,_ = select(lines,f['x'],f['y'],native)
        for a in 'ATU':
            assert trees[a]==Path(f'results/r457/{s}{a}.txt').read_text().splitlines()
(root/'parity.txt').write_text('32 archived A/T/U trees matched\n')

grid = tools/'grid.bin'
bins = np.array([8,4,8])
cells = np.indices(bins).reshape(3,-1).T
for seed in range(45801,45825):
    x,tape = inputs(seed+50)
    mask = x[:,0]<=3
    payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                       for i in range(0,len(x),250))
    rng = np.random.default_rng(seed+1000)
    start = clock()
    subprocess.run([tools/'r444','p',grid,'-','-'],capture_output=True,check=True)
    built = clock()
    gen = np.random.default_rng(seed)
    z = 1+((cells+gen.random((256,3)))/bins)[gen.permutation(256)]*[2,34,29]
    y = teach(z)
    labeled = clock()
    model = DecisionTreeRegressor(random_state=45550,min_samples_leaf=2).fit(z,y)
    lines = pack(model.tree_).splitlines()
    packed = clock()
    assert grid.read_bytes()==Path('results/r443/44001M.bin').read_bytes()
    assert not np.isin(x[:,0],z[:,0]).any()
    data = dict(z=z,y=y)
    ids = route(lines,x[mask])
    for rep in range(3):
        times = {}
        outputs = {}
        for method in rng.permutation(['ref','fast']):
            t = clock()
            trees,audit = select(lines,z,y,native if method=='fast' else score)
            times[method] = clock()-t
            outputs[method] = trees
        assert outputs['ref']==outputs['fast']
        for a in rng.permutation(['A','U']):
            path = root/f'{seed}{a}.txt'
            binary = tools/'tree.bin'
            t = clock()
            path.write_text('\n'.join(trees[a])+'\n')
            subprocess.run([tools/'r444','t',binary,path,'-'],capture_output=True,check=True)
            convert = clock()-t
            proc = subprocess.run([tools/'r444','H',grid,lines[0],binary],
                                  input=payload,capture_output=True,check=True)
            raw = np.frombuffer(proc.stdout,'u1').reshape(320,40250)
            p = raw[:,:39500].reshape(-1,158)
            tr = raw[:,39500:].reshape(-1,3)
            digest = sha256(proc.stdout).hexdigest()
            assert digest==data.setdefault(a+'digest',digest)
            if not rep:
                table = np.zeros((int(lines[0]),158),'u1')
                for leaf,*_ in audit:
                    table[leaf] = np.array(trees[a][leaf+1].split()[4:],int)
                assert np.array_equal(p[mask],table[ids])
                check_trace(p,np.arange(len(x)),tape,tr)
                data[a+'trace'] = tr.copy()
                data[a+'expected'] = native(x,p)
                assert np.max(abs(data[a+'expected'][mask]-score(x[mask],p[mask])))<1e-9
                assert data.setdefault('common',sha256(p[~mask].tobytes()).hexdigest())==sha256(p[~mask].tobytes()).hexdigest()
            print(json.dumps([seed,rep,a,built-start,labeled-built,packed-labeled,
                              times['ref'],times['fast'],convert,binary.stat().st_size,
                              *map(int,proc.stderr.split()),digest]),file=log,flush=True)
    np.savez_compressed(root/f'{seed}.npz',**data)
log.close()
