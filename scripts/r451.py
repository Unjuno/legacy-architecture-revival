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
src = Path('results/r450')
grid_x = np.array([(i/2,l,p/2) for i in range(6,71) for l in (2,9,26)
                   for p in range(2,61)],'<f8')
ref = np.frombuffer(subprocess.check_output([sys.argv[4]]),
                    dtype=[('policy','u1',158),('opt','<f8')])
assert len(ref)==len(grid_x)==11505
np.savez_compressed(root/'grid.npz',x=grid_x,y=ref['policy'])


def predict(tree,x):
    # Native traversal compares doubles, sklearn.predict casts inputs to float32.
    idx = np.zeros(len(x),int)
    for _ in range(tree.max_depth):
        active = np.flatnonzero(tree.feature[idx]>=0)
        nodes = idx[active]
        left = x[active,tree.feature[nodes]]<=tree.threshold[nodes]
        idx[active] = np.where(left,tree.children_left[nodes],tree.children_right[nodes])
    assert np.all(tree.feature[idx]<0)
    return np.rint(tree.value[idx,:,0]).astype('u1')


for j,seed in enumerate((45001,45005,45009)):
    with np.load(src/f'{seed}.npz') as f:
        x,tape,opt = f['grid'],np.unpackbits(f['tape'],axis=1),f['opt']
        low,labels = f['Sx'],f['Sy']
        specialist = f['P']
        specialist[f['ix']] = f['Spolicy']
        trace = f['Strace']
    rng = np.random.default_rng(seed+4000)
    payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                       for i in range(0,len(x),250))
    data = {}
    grid = root/f'{seed}P.bin'
    for rep in range(3):
        nodes = {}
        for a in rng.permutation(list('PSML')):
            path = root/f'{seed}{a}.bin'
            txt = path.with_suffix('.txt')
            if a=='P':
                ns,peak = map(int,subprocess.check_output(
                    [worker,'p',grid,'-','-'],stderr=subprocess.STDOUT).split())
                assert grid.read_bytes()==(src/grid.name).read_bytes()
                row = [0,0,0,ns]
            else:
                start = clock()
                z = low if a=='S' else np.vstack((grid_x,low))
                y = np.frombuffer(subprocess.check_output([teacher],input=z.tobytes()),
                                  'u1').reshape(len(z),158)
                labeled = clock()
                model = DecisionTreeRegressor(random_state=45021+j,min_samples_leaf=2,
                    max_leaf_nodes={'M':836,'L':2048,'S':None}[a]).fit(z,y)
                fitted = clock()
                nodes[a] = model.tree_.node_count
                txt.write_text(pack(model.tree_)+'\n')
                packed = clock()
                ns,peak = map(int,subprocess.check_output(
                    [worker,'t',path,txt,'-'],stderr=subprocess.STDOUT).split())
                row = [labeled-start,fitted-labeled,packed-fitted,ns]
                assert np.array_equal(y[-256:],labels)
                if a=='S':
                    assert txt.read_bytes()==(src/txt.name).read_bytes()
                else:
                    assert np.array_equal(y[:-256],ref['policy'])
                    if rep==0:
                        data[a] = predict(model.tree_,x)
            print(json.dumps([seed,rep,a.lower(),*row,path.stat().st_size]),file=log,flush=True)
        for a in rng.permutation(list('SML')):
            tree = root/f'{seed}{a}.bin'
            proc = subprocess.run([worker,'H' if a=='S' else 'T',grid if a=='S' else tree,
                                   str(nodes[a]),tree],input=payload,capture_output=True)
            assert proc.returncode==0,proc.stderr
            print(json.dumps([seed,rep,a,*map(int,proc.stderr.split())]),file=log,flush=True)
            raw = np.frombuffer(proc.stdout,'u1').reshape(1280,40250)
            pol = raw[:,:39500].reshape(-1,158)
            tr = raw[:,39500:].reshape(-1,3)
            assert np.array_equal(pol,specialist if a=='S' else data[a])
            assert np.array_equal(tr,trace if a=='S' else data.setdefault(a+'trace',tr))
    for a in 'ML':
        check_trace(data[a],np.arange(len(x)),tape,data[a+'trace'])
        assert np.array_equal(data[a+'trace'][:,2],trace[:,2])
        data[a+'gap'] = score(x,data[a])-opt
        assert data[a+'gap'].min()>-1e-9
    np.savez_compressed(root/f'{seed}.npz',**data)
log.close()
