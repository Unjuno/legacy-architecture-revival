"""Deterministic prefix selection under two robust assignment constraints."""
import json
import sys
from pathlib import Path
from functools import lru_cache
from time import perf_counter
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from r489 import I, D, edges
from r485 import votes, compile_policy

root = Path(sys.argv[1])
root.mkdir()
start = perf_counter()
trees = [t for _,_,t in json.loads(Path('results/r495/mix.json').read_text())]
vote = lru_cache(None)(votes)


def local(tree, prefix):
    counts = np.zeros((2,1024),dtype=int)
    for i in range(16*prefix,16*prefix+16):
        a = tree['actions'][i]
        if a < 0:
            continue
        b = format(i,'010b')
        m = sum((vote(tuple(tree['queries'][b[:j]]))!=int(y)).astype(int)<<j
                for j,y in enumerate(b))
        counts[0,m[a]] += 1
        np.add.at(counts[1],m,-99)
        counts[1,m[a]] += 100
    return counts


keys, columns = [], []
for p in range(64):
    seen = set()
    for k,t in enumerate(trees):
        col = local(t,p)
        if col.any() and col.tobytes() not in seen:
            seen.add(col.tobytes())
            keys.append((p,k))
            columns.append(col)
n = len(keys)
data = np.array(columns)
rows, lower = [], []


def add(coef, minimum):
    rows.append(np.r_[coef,np.zeros(22)])
    lower.append(minimum)
    return rows[-1]


for p in range(64):
    add([-int(j==p) for j,_ in keys],-1)
for a,threshold in enumerate([.6,0.]):
    x = data[:,a]
    add((x@I)/D,48*threshold)
    offset = n+11*a
    for i in range(11):
        for j in range(i):
            row = add(x[:,edges[i,j]],0)
            row[offset+i] = row[offset+j] = -1
    add(29*x[:,0],1920*threshold)[offset:offset+11] = 2
res = milp(np.zeros(n+22),integrality=np.r_[np.ones(n),np.zeros(22)],
           bounds=Bounds(np.r_[np.zeros(n),np.full(22,-np.inf)],np.inf),
           constraints=LinearConstraint(rows,lower,np.inf),
           options={'time_limit':120})
info = dict(seconds=perf_counter()-start,variables=n,message=res.message)
print(info,flush=True)
if res.x is not None:
    chosen = [(p,k) for (p,k),v in zip(keys,res.x) if v>.5]
    assert len(dict(chosen))==len(chosen)
    out = dict(queries=trees[0]['queries'].copy(),actions=[-1]*1024)
    for p,k in chosen:
        b = format(p,'06b')
        out['queries'].update({s:v for s,v in trees[k]['queries'].items() if s.startswith(b)})
        sl = slice(16*p,16*p+16)
        out['actions'][sl] = trees[k]['actions'][sl]
    info['choices'] = chosen
    (root/'tree.bin').write_bytes(compile_policy(out,depth=10))
    (root/'mix.json').write_text(json.dumps([[0,[10**7]*64,out]])+'\n')
(root/'search.json').write_text(json.dumps(info)+'\n')
