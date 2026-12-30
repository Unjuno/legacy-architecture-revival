"""Construct a prefix lottery from archived price responses."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import linprog, linear_sum_assignment
from r491 import optimize, D, edges, votes

root = Path(sys.argv[1])
root.mkdir()
assert sys.argv[3:] == ['four']
log = json.loads(Path('results/r494/log.json').read_text())
policies, columns, masks = [], [], []
for item in log:
    score, tree, _, coeff, margin = optimize(4,item['prices'],item['laws'],True)
    assert score == item['score']
    policies.append(tree)
    columns.extend(coeff[:,:2]/(48*D))
    correct = np.zeros_like(margin)
    for i,a in enumerate(tree['actions']):
        if a >= 0:
            b = format(i,'010b')
            m = sum(int(votes(tree['queries'][b[:j]])[a]!=int(y))<<j for j,y in enumerate(b))
            correct[i//16,m] += 1
    masks.extend(np.stack([correct,margin],axis=1))
    print(len(policies),flush=True)

c,r = np.array(columns).T
masks = np.array(masks)/(48*40)
rows = list(np.tile(np.eye(64),(1,len(log)))) + [-r]
rhs = [1.]*64 + [-1e-5]
trace = []
for _ in range(256):
    lp = linprog(-c,A_ub=rows,b_ub=rhs)
    trace.append([lp.message,lp.fun])
    if not lp.success:
        break
    added = False
    for a,minimum in enumerate([.6,0.]):
        matrix = (lp.x @ masks[:,a])[edges]
        np.fill_diagonal(matrix,np.inf)
        i,j = linear_sum_assignment(matrix)
        row = 29*masks[:,a,0]+masks[:,a,edges[i,j]].sum(axis=1)
        if row @ lp.x < minimum+9e-6:
            rows.append(-row)
            rhs.append(-minimum-1e-5)
            added = True
    if not added:
        weights = np.floor(lp.x.reshape(-1,64)*10**7).astype(int)
        assert weights.min()>=0 and weights.sum(axis=0).max()<=10**7
        out = [[i,w.tolist(),policies[i]] for i,w in enumerate(weights) if w.any()]
        (root/'mix.json').write_text(json.dumps(out)+'\n')
        break
(root/'trace.json').write_text(json.dumps(trace)+'\n')
print(trace[-1])
