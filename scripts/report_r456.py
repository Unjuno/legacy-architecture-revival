"""Paired training-draw bootstrap, conditional on the common evaluation set."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
stage = sys.argv[2]
if stage=='dev':
    seed,count,arms = 45600,12,'IBCDEL'
else:
    assert stage=='confirm'
    winner = json.loads((root.parent/'dev/summary.json').read_text())['winner']
    seed,count,arms = 45650,32,'IB'+winner
assert len(rows)==count*len(arms)
with np.load(root/'test.npz') as f:
    x,tape = f['x'],np.unpackbits(f['tape'],axis=1)
rng = np.random.default_rng(seed)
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
        if a!='I':
            scaled = unit*dict(B=[8,4,8],C=[16,2,8],D=[8,2,16],E=[4,8,8],L=[256]*3)[a]
            cell = np.floor(scaled)
            assert len(np.unique(cell,axis=0))==256
            if a=='L':
                assert all(len(np.unique(col))==256 for col in cell.T)
            unit = scaled-cell
        assert np.max(abs(unit-jitter))<1e-12
    with np.load(root/f'{digest}.npz') as f:
        n,r,answer = f['trace'].T
        assert np.array_equal(answer,truth) and np.all((r>0)&(r<=n)&(n<=80))
        pos = (tape*(np.arange(80)<n[:,None])).sum(axis=1)
        assert np.all(np.where(answer,pos>=2,n-pos>=79))
        means[sample,a] = [f['expected'].mean(),(n+x[:,2]*r/10).mean()]
out = {}
ix = np.random.default_rng(45699).integers(count,size=(20000,count))
for k,name in enumerate(('expected','actual')):
    v = {a:np.array([means[s,a][k] for s in range(seed+1,seed+count+1)]) for a in arms}
    result = {a:dict(values=t.tolist(),mean=t.mean(),sd=t.std(ddof=1)) for a,t in v.items()}
    if stage=='confirm':
        for a in 'IB':
            diff = v[a]-v[winner]
            lo,hi = np.quantile(diff[ix].mean(axis=1),[.00625,.99375])
            assert lo<hi
            verdict = 'PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN'
            result['vs'+a] = dict(saving=diff.mean(),ci=[lo,hi],verdict=verdict,
                                  wins=int((diff>0).sum()))
    out[name] = result
if stage=='dev':
    winner = min('CDEL',key=lambda a:out['expected'][a]['mean'])
out['winner'] = winner
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
