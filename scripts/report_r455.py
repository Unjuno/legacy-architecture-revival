"""Paired training-draw bootstrap, conditional on the common evaluation set."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==64
with np.load(root/'test.npz') as f:
    x,tape = f['x'],np.unpackbits(f['tape'],axis=1)
rng = np.random.default_rng(45500)
assert np.array_equal(x,rng.uniform([1,1,1],[3,35,30],(80000,3)))
assert np.array_equal(tape,rng.random(tape.shape)<np.where(
    np.arange(80)<64,x[:,0,None],x[:,1,None])/100)
truth = tape.sum(axis=1)>=2
means = {}
for sample,state,a,tree,digest,fit,draw,label,size in rows:
    assert state==45550 and (sample,a) not in means
    assert sha256((root/f'{tree}.txt').read_bytes()).hexdigest()==tree
    with np.load(root/f'{sample}{a}.npz') as f:
        z,y = f['x'],f['y']
        assert y.shape==(256,158) and len(np.unique(z,axis=0))==256
        unit = (z-1)/[2,34,29]
        assert np.all((unit>=0)&(unit<1))
        rng = np.random.default_rng(sample)
        jitter = rng.random((256,3))[rng.permutation(256)]
        if a=='B':
            scaled = unit*[8,4,8]
            cell = np.floor(scaled)
            assert len(np.unique(cell,axis=0))==256
            unit = scaled-cell
        assert np.max(abs(unit-jitter))<1e-12
    with np.load(root/f'{digest}.npz') as f:
        n,r,answer = f['trace'].T
        assert np.array_equal(answer,truth) and np.all((r>0)&(r<=n)&(n<=80))
        pos = (tape*(np.arange(80)<n[:,None])).sum(axis=1)
        assert np.all(np.where(answer,pos>=2,n-pos>=79))
        means[sample,a] = [f['expected'].mean(),(n+x[:,2]*r/10).mean()]
ix = np.random.default_rng(45599).integers(32,size=(20000,32))
out = {}
for k,name in enumerate(('expected','actual')):
    v = np.array([[means[s,a][k] for s in range(45501,45533)] for a in 'IB'])
    result = dict(values=v.tolist(),wins=int((v[0]>v[1]).sum()))
    for stat,fn in [('mean',lambda t:t.mean(axis=-1)),('sd',lambda t:t.std(axis=-1,ddof=1))]:
        i,b = fn(v)
        boot = fn(v[:,ix])
        lo,hi = np.quantile(boot[0]-boot[1],[.00625,.99375])
        assert lo<hi
        verdict = 'PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN'
        result[stat] = dict(I=i,B=b,saving=i-b,ci=[lo,hi],verdict=verdict)
    out[name] = result
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
