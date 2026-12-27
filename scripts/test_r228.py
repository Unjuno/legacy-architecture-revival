"""Replay labels, active questions and direct random scoring outside timing."""
import json
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from active_policy import policy, m
from r228 import exclusions, library, scan

lib = library(sys.argv[2])
seen = exclusions()
rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').open()))
assert len(rows)==384
hits = 0
for r in rows:
    gold = r['gold']
    assert tuple(gold[0]) not in seen
    seen.add(tuple(gold[0]))
    pool = scan(lib,r['trace'],0).astype(int)
    target = gold[0]+[gold[1]]
    hits += int((pool[:,1:]==target).all(1).any())
    rng = random.Random(r['key'])
    noise = [int(rng.random()<.05) for _ in range(56)]
    assert all(y==m.accepts(*gold,m.WORDS[q])^z for (q,y),z in zip(r['trace'],noise))

    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^noise[40+j]

    rng = random.Random(r['key']+2000000)
    qs = [rng.randrange(511) for _ in range(8)]
    for a in 'SRAL':
        log = r[a]
        k = 0
        if a!='S':
            ref = policy(pool,'random' if a=='R' else 'active',qs,answer,16 if a=='L' else 8)
            assert list(map(list,ref['trace']))==log['extra']
            k = ref['selected']
        assert log['k']==k and log['model']==pool[k,1:].tolist()
        assert log['exact']==(log['model']==target)
    assert r['A']['extra']==r['L']['extra'][:8]
print('384 tasks passed. Targets retained:',hits)
