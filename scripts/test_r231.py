"""Recompute loss from scratch and use explicit tuple keys at each vote."""
import json
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r230 import m, prepare, scan, setup, source

lib = setup(sys.argv[2])
rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').open()))
assert len(rows)==384
for r,ref in zip(rows,map(json.loads,source.open()),strict=True):
    assert r['key']==ref['key']
    rng = random.Random(r['key'])
    flips = [int(rng.random()<.05) for _ in range(56)]
    original = scan(lib,ref['trace'],0)
    prefix = ref['trace']+ref['A']['extra']
    for a in 'ON':
        body = original if a=='O' else prepare(lib,'N',original,prefix,1)
        states = np.zeros((1024,511),np.uint8)
        ix = np.arange(1024)
        for q in range(1,511):
            states[:,q] = body[ix,1+2*states[:,(q-1)//2]+(q-1)%2]
        votes = (body[:,11,None]>>states)&1
        errors = np.array([votes[:,q]!=y for q,y in prefix])
        first = errors[:40].sum(0)
        updated = errors.sum(0)
        ids = list(map(bytes,body[:,1:]))
        assert len(set(ids))==1024
        for b in 'ON':
            log = r[a+b]
            priority = first if b=='O' else updated
            ranks = sorted(range(1024),key=lambda i:(priority[i],ids[i]))
            loss = updated.copy()
            assert len(log['trace'])==8
            for j,(q,y) in enumerate(log['trace']):
                top = sorted(ranks,key=loss.__getitem__)[:16]
                options = np.flatnonzero(votes[top[0]]!=votes[top[1]])
                counts = votes[top].sum(0,dtype=int)
                assert q==min(options,key=lambda x:abs(counts[x]-8))
                assert y==m.accepts(*ref['gold'],m.WORDS[q])^flips[48+j]
                loss += votes[:,q]!=y
            winner = min(ranks,key=loss.__getitem__)
            assert ranks.index(winner)==log['k'] and list(ids[winner])==log['model']
            assert log['exact']==(log['model']==ref['gold'][0]+[ref['gold'][1]])
print('1536 traces, winners and exact labels passed')
