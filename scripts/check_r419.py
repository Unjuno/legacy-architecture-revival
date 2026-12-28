"""Independent integer closed-form probabilities and expected schedule costs."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def verify(n,spec,policies):
    s,l,price = spec
    states = [(j,e) for j in range(n) for e in (0,1) if j>=e and j-e<n-1]
    assert all(len(p)==len(states) and all(1<=k<=n-j for (j,e),k in zip(states,p)) for p in policies)
    # Each step increases j. No legal policy can skip a forced decision:
    # both terminal counts are monotone and mutually exclusive.
    values = [{} for _ in range(1+len(policies))]
    for i in reversed(range(len(states))):
        j,e = states[i]
        options = []
        for k in range(1,n-j+1):
            a = min(k,max(0,4*n//5-j))
            b = k-a
            zero = (100-s)**a*(100-l)**b
            one = a*s*(zero//(100-s))+b*l*(zero//(100-l))
            options.append(((10*k+price)*100**(n-j),zero,one))
        def cost(v,k):
            base,z,o = options[k-1]
            return base+z*v.get((j+k,e),0)+o*v.get((j+k,e+1),0)
        values[0][j,e] = min(cost(values[0],k) for k in range(1,n-j+1))
        for v,p in zip(values[1:],policies):
            v[j,e] = cost(v,p[i])
    opt = values[0][0,0]
    assert all(v[0,0]>=opt for v in values)
    assert (values[1][0,0]-opt)/opt<1e-12
    return [v[0,0]/opt-1 for v in values[1:]]


def audit(root):
    tasks = np.load(root/'specs.npy').tolist()
    assert len(set(map(tuple,tasks)))==len(tasks)==2432
    seen = set(map(tuple,np.load('results/r416/training.npz')['spec']))
    for p in ('r416','r418'):
        with open(f'results/{p}/audit.jsonl') as src:
            seen.update(tuple(r['spec']) for r in map(json.loads,src))
    assert seen.isdisjoint(map(tuple,tasks))
    with gzip.open(root/'tasks.jsonl.gz') as src:
        for n in (10,20,40,80):
            blocks = []
            for fit in range(41911,41914):
                rows = [json.loads(next(src)) for _ in range(384)]
                for rep in range(7):
                    assert sorted(r['runs'][rep][1] for r in rows)==list(range(384))
                for i,r in enumerate(rows):
                    assert r['n']==n and r['fit']==fit and r['spec']==tasks[2048+i]
                    assert r['seed']==41901+i//128 and len(r['runs'])==7
                    assert all(k==rep and arm in (0,1) and min(d,t)>0
                               for rep,(k,pos,arm,d,t) in enumerate(r['runs']))
                blocks.append(rows)
            for group in zip(*blocks):
                first = group[0]
                assert all(r['D']==first['D'] for r in group)
                errors = verify(n,first['spec'],[first['D']]+[r['T'] for r in group])
                yield dict(n=n,spec=first['spec'],excess=errors,ns=[
                    np.median(np.array(r['runs'])[:,3:],axis=0).astype(int).tolist() for r in group])
        assert next(src,None) is None


if __name__=='__main__':
    root = Path(sys.argv[1])
    with (root/'audit.jsonl').open('x') as dst:
        for row in audit(root):
            print(json.dumps(row),file=dst)
