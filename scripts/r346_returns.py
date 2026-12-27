"""Post hoc final loss attribution on targets returning at question 40."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

def rank(bank,trace,target):
    loss = bank[:,0].astype(int)
    for q,y in trace[40:]:
        h = np.zeros(len(bank),int)
        for b in bin(q+1)[3:]:
            h = bank[np.arange(len(bank)),1+2*h+int(b)]
        loss += ((bank[:,11]>>h)&1)!=y
    idx = np.flatnonzero((bank[:,1:]==target).all(1)).item()
    return dict(target_loss=int(loss[idx]),best=int(loss.min()),
                tied=int(sum(loss==loss.min())),winner=bool(idx==loss.argmin()))

out = []
with gzip.open(Path(sys.argv[1])/'tasks.jsonl.gz','rt') as f:
    for r in map(json.loads,f):
        t,b = r['gold']
        banks = {a:np.frombuffer(bytes.fromhex(v),np.uint8).reshape(1024,12)
                 for a,v in r['banks'].items()}
        if [(banks[k][:,1:]==t+[b]).all(1).any() for k in 'FR']!=[False,True]:
            continue
        obs = {a:rank(banks['R'],r[a],t+[b]) for a in 'FR'}
        assert all(obs[a]['winner']==r[a+'R']['exact'] for a in 'FR')
        out.append(dict(key=r['key'],**obs))
print(json.dumps(out,indent=2))
