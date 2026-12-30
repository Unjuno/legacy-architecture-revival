"""Verify candidate identities and estimate conditional transfer across fits."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
src = Path('results/r456/confirm')
records = {(s,a):r for s,a,*r in map(json.loads,(root/'runs.jsonl').read_text().splitlines())}
assert len(records)==96
with np.load(root/'test.npz') as f:
    x,tape = f['x'],np.unpackbits(f['tape'],axis=1)
rng = np.random.default_rng(45700)
assert np.array_equal(x,rng.uniform([1,1,1],[3,35,30],(80000,3)))
assert np.array_equal(tape,rng.random(tape.shape)<np.where(
    np.arange(80)<64,x[:,0,None],x[:,1,None])/100)
truth = tape.sum(axis=1)>=2
groups = []
for s,state,arm,tree,*rest in map(json.loads,(src/'runs.jsonl').read_text().splitlines()):
    if arm!='B':
        continue
    with np.load(src/f'{s}B.npz') as f:
        labels = f['y']
    trees = {a:(root/f'{s}{a}.txt').read_text().splitlines() for a in 'ATU'}
    assert trees['A']==(src/f'{tree}.txt').read_text().splitlines()
    assert len({records[s,a][1] for a in 'ATU'})==1
    for a in 'TU':
        assert [line.split()[:4] for line in trees[a]]==[line.split()[:4] for line in trees['A']]
    audit = json.loads((root/f'{s}.json').read_text())
    assert sorted(i for _,ix,_,_ in audit for i in ix)==list(range(256))
    g = dict(sample=s,leaves=len(audit),selection_ns=records[s,'A'][0],
             candidate_rows=sum(len(ix)*len(v) for _,ix,v,_ in audit))
    for j,a in enumerate('ATU'):
        train,changed = 0,0
        for leaf,ix,v,choices in audit:
            assert len(v)==len(ix)+1
            assert choices==[0,1+int(np.argmin(v[1:])),int(np.argmin(v))]
            k = choices[j]
            candidate = labels[ix[k-1]] if k else np.rint(labels[ix].mean(axis=0))
            assert np.array_equal(candidate,np.array(trees[a][leaf+1].split()[4:],int))
            train += len(ix)*v[k]/256
            changed += trees[a][leaf+1]!=trees['A'][leaf+1]
        with np.load(root/f'{s}{a}.npz') as f:
            n,r,y = f['trace'].T
            pos = (tape*(np.arange(80)<n[:,None])).sum(axis=1)
            assert np.array_equal(y,truth) and np.all(np.where(y,pos>=2,n-pos>=79))
            assert np.all((r>0)&(r<=n)&(n<=80))
            g[a] = dict(train=train,changed=changed,expected=f['expected'].mean(),
                        actual=(n+x[:,2]*r/10).mean())
    groups.append(g)
assert [g['sample'] for g in groups]==list(range(45651,45683))
ix = np.random.default_rng(45799).integers(32,size=(20000,32))
out = dict(groups=groups)
for a in 'TU':
    out[a] = {}
    for k in ('train','expected','actual'):
        d = np.array([g['A'][k]-g[a][k] for g in groups])
        result = dict(mean=d.mean(),wins=int((d>0).sum()))
        if k!='train':
            lo,hi = np.quantile(d[ix].mean(axis=1),[.00625,.99375])
            assert lo<hi
            result.update(ci=[lo,hi],verdict='PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN')
        out[a][k] = result
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
