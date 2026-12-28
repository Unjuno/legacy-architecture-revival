"""Isolated native deployment, with reference work in separate processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import numpy as np
from r440 import check_trace, score

root, tools = map(Path,sys.argv[1:3])
from mix462 import mixtures,COUNTS,N
from tempfile import TemporaryFile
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


def fused(lines,z,y):
    assert z.shape==(256,3) and z.dtype==np.float64
    assert y.shape==(256,158) and y.dtype==np.uint8
    powers = np.hstack([(1-z[:,i,None]/100)**np.arange(n)
                        for i,n in enumerate((65,17))])
    wire = z.tobytes()+y.tobytes()+powers.tobytes()+('\n'.join(lines)+'\n').encode()
    return subprocess.check_output([tools/'select459'],input=wire).decode().splitlines()


with (root/'parity.jsonl').open('x') as logcheck:
    for s in [*range(45651,45683),*range(45801,45825)]:
        old = s<45801
        src = Path('results/r457' if old else 'results/r458')
        archive = Path(f'results/r456/confirm/{s}B.npz') if old else src/f'{s}.npz'
        with np.load(archive) as f:
            lines = (src/f'{s}A.txt').read_text().splitlines()
            got = fused(lines,f['x' if old else 'z'],f['y'])
            want = (src/f'{s}U.txt').read_text().splitlines()
            print(json.dumps([s,got==want]),file=logcheck)
            assert got==want, s

grid = tools/'grid.bin'
bins = np.array([8,4,8])
cells = np.indices(bins).reshape(3,-1).T
for seed in range(46201,46225):
    streams = {k:(x,tape) for k,x,tape in mixtures(seed)}
    x = streams[COUNTS[-1]][0]
    rng = np.random.default_rng(seed+1000)
    start = clock()
    subprocess.run([tools/'r444','p',grid,'-','-','2'],capture_output=True,check=True)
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
    files = {}
    for k,(x,tape) in streams.items():
        files[k] = TemporaryFile()
        for i in range(0,N,250):
            files[k].write(x[i:i+250].tobytes()+tape[i:i+250].tobytes())
    digests = {}
    for rep in range(3):
        times = {}
        outputs = {}
        for method in rng.permutation(['ref','fast']):
            t = clock()
            if method=='fast':
                chosen = fused(lines,z,y)
            else:
                reference,audit = select(lines,z,y)
                chosen = reference['U']
            times[method] = clock()-t
            outputs[method] = chosen
        assert outputs['ref']==outputs['fast']
        trees = dict(A=lines,U=outputs['fast'])
        costs = {}
        for a in rng.permutation(['A','U']):
            path = root/f'{seed}{a}.txt'
            t = clock()
            path.write_text('\n'.join(trees[a])+'\n')
            subprocess.run([tools/'r444','t',tools/a,path,'-','2'],capture_output=True,check=True)
            costs[a] = clock()-t
        for k in rng.permutation(COUNTS):
            x,tape = streams[k]
            mask = x[:,0]<=3
            assert mask.sum()==k
            for a in rng.permutation(['A','U']):
                files[k].seek(0)
                with TemporaryFile() as out:
                    proc = subprocess.run([tools/'r444','H',grid,lines[0],tools/a,'2'],
                                          stdin=files[k],stdout=out,stderr=subprocess.PIPE,check=True)
                    out.seek(0)
                    raw = out.read()
                digest = sha256(raw).hexdigest()
                assert digest==digests.setdefault((k,a),digest)
                print(json.dumps([seed,rep,int(k),a,built-start,labeled-built,packed-labeled,
                                  times['ref'],times['fast'],costs[a],(tools/a).stat().st_size,
                                  *map(int,proc.stderr.split()),digest]),file=log,flush=True)
                if rep:
                    continue
                buf = np.frombuffer(raw,'u1').reshape(N//250,40250)
                p = buf[:,:39500].reshape(-1,158)
                tr = buf[:,39500:].reshape(-1,3)
                table = np.zeros((int(lines[0]),158),'u1')
                for leaf,*_ in audit:
                    table[leaf] = np.array(trees[a][leaf+1].split()[4:],int)
                assert np.array_equal(p[mask],table[route(lines,x[mask])])
                check_trace(p,np.arange(N),tape,tr)
                common = sha256(p[~mask].tobytes()).hexdigest()
                assert data.setdefault(f'common{k}',common)==common
                data[f'{a}{k}trace'] = tr.copy()
                use = mask if a=='U' else np.ones(N,bool)
                v = native(x[use],p[use])
                assert np.max(abs(v[::100]-score(x[use][::100],p[use][::100])))<1e-9
                data[f'{a}{k}expected'] = v
    for f in files.values():
        f.close()
    np.savez_compressed(root/f'{seed}.npz',**data)
log.close()
