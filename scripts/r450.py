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
from r440 import inputs, predict
train = np.load('results/r419/specs.npy')[:2048].astype('<f8')
for j,seed in enumerate((45001,45005,45009)):
    x,tape = (np.concatenate(parts) for parts in zip(*(inputs(seed+i) for i in range(4))))
    mask = x[:,0]<=3
    payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                       for i in range(0,len(x),250))
    rng = np.random.default_rng(seed+1000)
    data = dict(grid=x,tape=np.packbits(tape,axis=1),ix=np.flatnonzero(mask))
    grid = root/f'{seed}P.bin'
    fit = 41911+j
    for rep in range(5):
        nodes = {}
        for a in rng.permutation(list('PTS')):
            path = root/f'{seed}{a}.bin'
            txt = path.with_suffix('.txt')
            if a=='P':
                ns,peak = map(int,subprocess.check_output(
                    [worker,'p',grid,'-','-'],stderr=subprocess.STDOUT).split())
                assert grid.read_bytes()==Path('results/r443/44001M.bin').read_bytes()
                row = [0,0,0,ns]
            else:
                start = clock()
                z = train if a=='T' else np.random.default_rng(45021+j).uniform(
                    [1,1,1],[3,35,30],(256,3))
                y = np.frombuffer(subprocess.check_output([teacher],input=z.tobytes()),
                                  'u1').reshape(len(z),158)
                labeled = clock()
                model = DecisionTreeRegressor(random_state=fit if a=='T' else 45021+j,min_samples_leaf=2).fit(z,y)
                fitted = clock()
                nodes[a] = model.tree_.node_count
                txt.write_text(pack(model.tree_)+'\n')
                packed = clock()
                ns,peak = map(int,subprocess.check_output(
                    [worker,'t',path,txt,'-'],stderr=subprocess.STDOUT).split())
                row = [labeled-start,fitted-labeled,packed-fitted,ns]
                if a=='T':
                    assert np.array_equal(y,np.load('results/r419/labels80.npy'))
                    assert txt.read_bytes()==Path(f'results/r419/80-{fit}.txt').read_bytes()
                else:
                    for k,v in [('x',z),('y',y),('policy',np.rint(model.predict(x[mask])).astype('u1'))]:
                        assert np.array_equal(data.setdefault(a+k,v),v)
            print(json.dumps([seed,rep,a.lower(),*row,path.stat().st_size]),file=log,flush=True)
        for a in rng.permutation(list('PTS')):
            key = 'S' if a=='P' else a
            tree = root/f'{seed}{key}.bin'
            proc = subprocess.run([worker,'H' if a=='S' else a,tree if a=='T' else grid,
                                   str(nodes[key]),tree],input=payload,capture_output=True)
            assert proc.returncode==0,proc.stderr
            print(json.dumps([seed,rep,a,*map(int,proc.stderr.split())]),file=log,flush=True)
            raw = np.frombuffer(proc.stdout,'u1').reshape(1280,40250)
            pol = raw[:,:39500].reshape(-1,158)
            tr = raw[:,39500:].reshape(-1,3)
            for suffix,arr in [('',pol),('trace',tr)]:
                assert np.array_equal(data.setdefault(a+suffix,arr),arr)
    audit = subprocess.run([worker,'A','-','0','-'],input=payload,capture_output=True,check=True)
    ref = np.frombuffer(audit.stdout,'u1').reshape(1280,42250)
    assert np.array_equal(data['P'],ref[:,:39500].reshape(-1,158))
    assert np.array_equal(data['T'],predict(fit,x))
    assert np.array_equal(data['S'][mask],data['Spolicy'])
    assert np.array_equal(data['S'][~mask],data['P'][~mask])
    data['opt'] = ref[:,40250:].copy().view('<f8').ravel()
    for a in 'PTS':
        check_trace(data[a],np.arange(len(x)),tape,data[a+'trace'])
        data[a+'gap'] = score(x,data[a])-data['opt']
        assert data[a+'gap'].min()>-1e-9
    del data['S']
    np.savez_compressed(root/f'{seed}.npz',**data)
log.close()
