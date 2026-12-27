"""Independent product traversal, disjointness and packed outcome checks."""
import json
import sys
from pathlib import Path
import numpy as np


def equivalent(t,b):
    todo = [(0,0)]
    seen = set()
    while todo:
        i,j = todo.pop()
        if (i,j) in seen:
            continue
        seen.add((i,j))
        if ((t[-1]>>i)^(b[-1]>>j))&1:
            return False
        todo.extend((t[2*i+k],b[2*j+k]) for k in (0,1))
    return True


with np.load('results/r181/train.npz') as f:
    seen = set(map(tuple,f['y'][:,:50].reshape(-1,10,5).argmax(2)))
root = Path(sys.argv[1])
with (root/'tasks.jsonl').open() as src:
    for i,r in enumerate(map(json.loads,src)):
        assert r['key']==(29101+i//128)*1000+i%128
        t,b = r['gold']
        assert tuple(t) not in seen and len(r['trace'])==40
        seen.add(tuple(t))
        assert set(r['arms'])==set('FCAD')
        for a in r['arms'].values():
            raw = bytes.fromhex(a['table'])
            assert equivalent(t+[b],raw)==a['exact']
            assert 1024-(int(r['truth'],16)^int(a['labels'],16)).bit_count()==a['correct']
            assert len(a['serve'])==5 and min(a['serve'])>0
assert i==383
print('384 disjoint tasks and 1536 product equivalence and accuracy checks passed')

# Post hoc consistency diagnostic on noisy observations.
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r228 import m
errors = []
with (root/'tasks.jsonl').open() as src:
    for r in map(json.loads,src):
        row = []
        for arm in 'FCAD':
            t = bytes.fromhex(r['arms'][arm]['table'])
            row.append(sum(m.accepts(t[:10],t[10],m.WORDS[q])!=y for q,y in r['trace']))
        errors.append(row)
print('FCAD observed errors',np.sum(errors,axis=0),'D worse than C',sum(d>c for f,c,a,d in errors))
