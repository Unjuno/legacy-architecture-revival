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


rng = np.random.default_rng(test_seed)
x = rng.uniform([1,1,1],[3,35,30],(80000,3))
rates = x[:,(np.arange(80)>=64).astype(int)]
tape = (rng.random(rates.shape)<rates/100).astype('u1')
payload = b''.join(x[i:i+250].tobytes()+tape[i:i+250].tobytes()
                   for i in range(0,len(x),250))
np.savez_compressed(root/'test.npz',x=x,tape=np.packbits(tape,axis=1))

src = Path('results/r456/confirm')
records = [r for r in map(json.loads,(src/'runs.jsonl').read_text().splitlines()) if r[2]=='B']


def route(lines,grid):
    ids = np.zeros(len(grid),int)
    for i,line in enumerate(lines[1:]):
        col,left,right,cut = line.split()[:4]
        if int(col)>=0:
            ix = np.flatnonzero(ids==i)
            ids[ix] = np.where(grid[ix,int(col)]<=float(cut),int(left),int(right))
    return ids


def select(lines,z,y):
    leaves = route(lines,z)
    trees = {a:lines.copy() for a in 'ATU'}
    cases,policies,groups = [],[],[]
    for leaf in np.unique(leaves):
        ix = np.flatnonzero(leaves==leaf)
        mean = np.rint(y[ix].mean(axis=0)).astype('u1')
        old = np.array(lines[leaf+1].split()[4:],int)
        assert np.array_equal(old,mean) and len(ix)>=2
        candidates = np.vstack((mean,y[ix]))
        groups.append((leaf,ix,candidates))
        cases.append(np.tile(z[ix],(len(candidates),1)))
        policies.append(np.repeat(candidates,len(ix),axis=0))
    losses = score(np.vstack(cases),np.vstack(policies))
    offset = 0
    audit = []
    for leaf,ix,candidates in groups:
        end = offset+len(ix)*len(candidates)
        values = losses[offset:end].reshape(len(candidates),len(ix)).mean(axis=1)
        offset = end
        choices = [0,1+int(values[1:].argmin()),int(values.argmin())]
        prefix = lines[leaf+1].split()[:4]
        for a,k in zip('ATU',choices):
            trees[a][leaf+1] = ' '.join(prefix+list(map(str,candidates[k])))
        audit.append([int(leaf),ix.tolist(),values.tolist(),choices])
    assert offset==len(losses) and trees['A']==lines
    return trees,audit


for sample,state,_,tree,*_ in records:
    lines = (src/f'{tree}.txt').read_text().splitlines()
    with np.load(src/f'{sample}B.npz') as f:
        z,y = f['x'],f['y']
    assert np.array_equal(teach(z),y) and not np.isin(x[:,0],z[:,0]).any()
    start = clock()
    trees,audit = select(lines,z,y)
    elapsed = clock()-start
    (root/f'{sample}.json').write_text(json.dumps(audit)+'\n')
    ids = route(lines,x)
    for a,model in trees.items():
        path = root/f'{sample}{a}.txt'
        path.write_text('\n'.join(model)+'\n')
        binary = tools/'tree.bin'
        subprocess.run([tools/'r444','t',binary,path],capture_output=True,check=True)
        proc = subprocess.run([tools/'r444','T',binary,model[0]],input=payload,
                              capture_output=True,check=True)
        raw = np.frombuffer(proc.stdout,'u1').reshape(320,40250)
        policy = raw[:,:39500].reshape(-1,158)
        trace = raw[:,39500:].reshape(-1,3)
        table = np.zeros((int(model[0]),158),'u1')
        for leaf,*_ in audit:
            table[leaf] = np.array(model[leaf+1].split()[4:],int)
        assert np.array_equal(policy,table[ids])
        check_trace(policy,np.arange(len(x)),tape,trace)
        rec = np.empty(len(x),dtype=[('x','<f8',3),('policy','u1',158)])
        rec['x'],rec['policy'] = x,policy
        v = np.frombuffer(subprocess.check_output([tools/'score452'],input=rec.tobytes()),'<f8')
        assert len(v)==len(x) and np.isfinite(v).all()
        assert np.max(abs(v[::100]-score(x[::100],policy[::100])))<1e-9
        np.savez_compressed(root/f'{sample}{a}.npz',trace=trace,expected=v)
        print(json.dumps([sample,a,elapsed if a=='A' else 0,binary.stat().st_size,
                          *map(int,proc.stderr.split())]),file=log,flush=True)
log.close()
