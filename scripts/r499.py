"""Fit a private lottery with a guaranteed independent noise envelope."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog
from r485 import votes
from r489 import edges
from functools import lru_cache

root = Path(sys.argv[1])
root.mkdir()
mix = json.loads(Path('results/r495/mix.json').read_text())
vote = lru_cache(None)(votes)
n = len(mix)*64
counts = np.zeros((n,2,1024),dtype=int)
for k,(_,_,tree) in enumerate(mix):
    for i,a in enumerate(tree['actions']):
        if a<0:
            continue
        b = format(i,'010b')
        m = sum((vote(tuple(tree['queries'][b[:j]]))!=int(y)).astype(int)<<j
                for j,y in enumerate(b))
        c,e = counts[64*k+i//16]
        np.add.at(e,m,1)
        c[m[a]] += 1
        e[m[a]] -= 1

rows, rhs = [], []


def add(x,minimum,gate=True):
    rows.append(np.r_[-x,np.zeros(22),float(gate)])
    rhs.append(-minimum)
    return rows[-1]


for row in np.tile(np.eye(64),(1,len(mix))):
    add(-row,-1,False)
w = np.array([[p**m.bit_count()*(1-p)**(10-m.bit_count())/48
               for m in range(1024)] for p in (.05,.051)])
c,e = counts.transpose(1,0,2)
lo = c@w.min(axis=0)
add(lo,.6)
add(lo-99*(e@w.max(axis=0)),0)
for a,x in enumerate([c,c-99*e]):
    offset = n+11*a
    for i in range(11):
        for j in range(i):
            row = add(x[:,edges[i,j]],0,False)
            row[offset+i] = row[offset+j] = 1
    for p in (.05,.051):
        add((1-5.5*p)*x[:,0]/48,0 if a else .6)[offset:offset+11] = -p/48
lp = linprog(np.r_[np.zeros(n+22),-1],A_ub=rows,b_ub=rhs,
             bounds=[(0,1)]*n+[(None,None)]*23)
(root/'fit.json').write_text(json.dumps(dict(message=lp.message,objective=lp.fun))+'\n')
assert lp.success
weights = np.floor(lp.x[:n].reshape(-1,64)*10**7).astype(int)
assert weights.min()>=0 and weights.sum(axis=0).max()<=10**7
out = [[i,w.tolist(),tree] for (i,_,tree),w in zip(mix,weights) if w.any()]
(root/'mix.json').write_text(json.dumps(out)+'\n')
print(lp.fun,len(out),flush=True)
