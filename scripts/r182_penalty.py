"""Post hoc local counterfactual at depth seven. Freeze depth-six survivors."""
import json, sys
from pathlib import Path
from collections import Counter
import numpy as np
from dfa_five import catalogue

root = Path(sys.argv[1])
t = catalogue()[0]
prefix = [np.unique(t[:,:k],axis=0) for k in [6,7]]
parent = {tuple(u):i for i,u in enumerate(prefix[0])}
ancestors = np.array([parent[tuple(u[:-1])] for u in prefix[1]])
paths = []
for u in prefix:
    states = np.zeros((len(u),511),int)
    edges = np.full((len(u),12),5,int)
    edges[:,:u.shape[1]] = u
    for q in range(1,511):
        states[:,q] = edges[np.arange(len(u)),2*states[:,(q-1)//2]+(q-1)%2]
    paths.append(states)
counts = Counter()
with (root/'local.jsonl').open('x') as fh:
    for r,s in zip(map(json.loads,open('results/r180/tasks.jsonl')),
                   map(json.loads,(root/'scores.jsonl').open()),strict=True):
        q,y = np.array(r['trace']).T
        keep = np.ones(len(prefix[0]),bool)
        for j in range(2):
            ix = np.flatnonzero(keep)
            h = paths[j][ix][:,q]
            errors = sum(np.minimum((h[:,y==1]==v).sum(1),(h[:,y==0]==v).sum(1)) for v in range(5))
            missing = (h==5).sum(1)
            top = (4*errors+missing).argsort(kind='stable')[:256]
            if j==0:
                keep = np.isin(ancestors,ix[top])
        correct = (prefix[1][ix]==r['gold'][0][:7]).all(1)
        assert correct.any()==(s['C']['drop']!=6)
        if not correct.any():
            continue
        before = bool(correct[top].any())
        after = bool(correct[errors.argsort(kind='stable')[:256]].any())
        assert before==(s['C']['drop']!=7)
        counts[before,after]+=1
        print(json.dumps(dict(key=r['key'],original=before,no_penalty=after,
                              unresolved=int(missing[correct][0]))),file=fh)
print(counts)
