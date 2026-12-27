"""Independent Python replay of question choices and four final rankings."""
import json
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from active_policy import policy
from r230 import m, scan, setup, source, prepare


def score(pool,extra):
    loss = pool[:,0].copy()
    for q,y in extra:
        h = np.zeros(len(pool),int)
        for ch in m.WORDS[q]:
            h = pool[np.arange(len(pool)),1+2*h+(ch=='b')]
        loss += ((pool[:,11]>>h)&1)!=y
    return loss


lib = setup(sys.argv[2])
rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').open()))
assert len(rows)==384
for ref,r in zip(map(json.loads,source.open()),rows,strict=True):
    assert ref['key']==r['key']
    rng = random.Random(r['key'])
    flips = [int(rng.random()<.05) for _ in range(56)]
    gold = ref['gold']
    target = gold[0]+[gold[1]]
    original = scan(lib,ref['trace'],0)
    prefix = ref['trace']+ref['A']['extra']
    old = original.astype(int)
    old[:,0] = score(old,prefix[40:])
    new = prepare(lib,'N',original,prefix,1).astype(int)
    check = new.copy()
    check[:,0] = 0
    assert np.array_equal(score(check,prefix),new[:,0])

    def answer(q,j):
        return m.accepts(*gold,m.WORDS[q])^flips[48+j]

    for b,pool in [('O',old),('N',new)]:
        assert r[b+'_hit']==bool((pool[:,1:]==target).all(1).any())
        trace = policy(pool,'active',None,answer)['trace']
        assert list(map(list,trace))==r[b]
        for a in 'ON':
            log = r[a+b]
            k = int(score(pool,r[a]).argmin())
            assert log['k']==k and pool[k,1:].tolist()==log['model']
            assert log['exact']==(target==log['model'])
print('768 question sequences and 1536 final rankings passed')
