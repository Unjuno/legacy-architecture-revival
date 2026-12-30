"""Finite two-factor decomposition of mean work, conditional on the queries."""
from hashlib import sha256
import json
from pathlib import Path
from statistics import NormalDist
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==54
states = [45021,45022,45023]
with np.load(root/'test.npz') as f:
    x,tape = f['x'],np.unpackbits(f['tape'],axis=1)
truth = tape.sum(axis=1)>=2
assert len(x)==80000
work,trees,outputs = {},{},{}
for sample,state,a,tree,digest,ns in rows:
    assert sha256((root/f'{tree}.txt').read_bytes()).hexdigest()==tree
    key = (sample,state,a)
    assert key not in work
    trees[key],outputs[key] = tree,digest
    with np.load(root/f'{digest}.npz') as f:
        n,r,y = f['trace'].T
        assert np.array_equal(y,truth) and np.all((r>0)&(r<=n)&(n<=80))
        pos = np.sum(tape*(np.arange(80)<n[:,None]),axis=1)
        assert np.all(np.where(y,pos>=2,n-pos>=79))
        work[key] = dict(expected=f['expected'],actual=n+x[:,2]*r/10)


def decompose(v):
    centered = v-v.mean()
    row = centered.mean(axis=1,keepdims=True)
    col = centered.mean(axis=0,keepdims=True)
    ss = np.array([np.mean(w*w) for w in (row,col,centered-row-col)])
    assert abs(ss.sum()-np.mean(centered**2))<1e-12
    return dict(means=v.tolist(),fractions=(ss/ss.sum()).tolist() if ss.sum() else None)


z = NormalDist().inv_cdf(1-.05/12)
report = dict(z=z)
for a,samples,group in [('S',states,'specialist'),('L',states,'large'),
                        ('S',list(range(45401,45413)),'fresh')]:
    keys = [[(s,t,a) for t in states] for s in samples]
    out = dict(samples=samples,unique_trees=[len({trees[k] for k in row}) for row in keys],
               unique_outputs=[len({outputs[k] for k in row}) for row in keys])
    for name in ('expected','actual'):
        out[name] = decompose(np.array([[work[k][name].mean() for k in row] for row in keys]))
    report[group] = out
for name in ('expected','actual'):
    gaps = np.array([[work[s,t,'S'][name]-work[s,t,'L'][name] for t in states] for s in states])
    tests = []
    for d in gaps[1]-(gaps[0]+gaps[2])/2:
        radius = z*d.std(ddof=1)/np.sqrt(len(d))
        tests.append([d.mean()-radius,d.mean(),d.mean()+radius])
    verdict = ('PASS' if all(lo>0 for lo,_,hi in tests) else
               'FAIL' if any(hi<=0 for lo,_,hi in tests) else 'UNCERTAIN')
    report[name] = dict(verdict=verdict,tests=tests,**decompose(gaps.mean(axis=2)))
with (root/'summary.json').open('x') as out:
    print(json.dumps(report,indent=2),file=out)
