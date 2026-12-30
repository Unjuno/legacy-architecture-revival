"""Post hoc probability of drawing the canonical target before rejection."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.special import expit

root = Path(sys.argv[1])
with (root/'mass.jsonl').open('x') as fh:
    for i,r in enumerate(map(json.loads,open('results/r180/tasks.jsonl'))):
        if i%128==0:
            a,b,c,d = np.load(root/f'{18101+i//128}.npz').values()
        rec = dict(key=r['key'])
        t,mask = r['gold']
        for arm in 'GUP':
            x = np.zeros((1,511),np.float32)
            if arm=='G':
                for q,y in r['trace']:
                    x[0,q] = 2*y-1
            p = np.full(55,.5) if arm=='U' else expit(np.maximum(x@a+c,0)@b+d)[0].astype(float)
            mass = 1.
            seen = 1
            for j,v in enumerate(t):
                weights = p[5*j:5*j+min(seen+1,5)].clip(min=1e-7)
                if j%2 and seen<min(5,2+j//2):
                    assert v==seen
                else:
                    mass *= weights[v]/weights.sum()
                seen = max(seen,1+v)
            for j in range(5):
                mass *= p[50+j] if (mask>>j)&1 else 1-p[50+j]
            assert 0<mass<1
            rec[arm] = float(mass)
        print(json.dumps(rec),file=fh)
