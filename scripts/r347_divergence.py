"""Post hoc first change with identical histories and posterior weights."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def vote(w):
    h = np.zeros(1024,np.uint8)
    for c in w:
        h = bank[idx,1+2*h+int(c=='b')]
    return (bank[:,11]>>h)&1


idx = np.arange(1024)
out = {s:dict(tasks=0,gains=0,losses=0) for s in ('same','tie','strict')}
with gzip.open(Path(sys.argv[1])/'tasks.jsonl.gz','rt') as f:
    for r in map(json.loads,f):
        bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
        loss = bank[:,0].astype(int)
        group = 'same'
        for (s,y),(e,z) in zip(r['S']['trace'],r['E']['trace'],strict=True):
            if s!=e:
                assert len(e)==16
                gap = loss-loss.min()
                weights = 19*(gap==0)+(gap==1)
                def margin(w):
                    return abs(2*(vote(w)@weights)-weights.sum())
                left,right = margin(s),margin(e)
                assert left>=right
                group = 'tie' if left==right else 'strict'
                break
            assert y==z
            loss += vote(s)!=y
        delta = int(r['E']['exact'])-int(r['S']['exact'])
        out[group]['tasks'] += 1
        out[group]['gains'] += int(delta>0)
        out[group]['losses'] += int(delta<0)
print(json.dumps(out,indent=2))
