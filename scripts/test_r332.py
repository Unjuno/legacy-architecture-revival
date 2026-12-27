"""Independently check frozen final banks and scalar execution."""
from itertools import product
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import run,equivalent,fit

words = [w for n in range(9) for w in product((0,1),repeat=n)]
strings = [''.join('ab'[i] for i in w) for w in words]
seen = set()
for seed in range(32701,32704):
    with np.load(f'results/r327_retry/{seed}.npz') as f:
        seen.update(map(tuple,f['edges']))
with open('results/r324/tasks.jsonl') as src:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
with (Path(sys.argv[1])/'tasks.jsonl').open() as src:
    for i,r in enumerate(map(json.loads,src)):
        key = r['key']
        assert key==(33201+i//128)*10000+i%128
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key)
        assert len({q for q,y in r['trace']})==len(r['trace'])==48
        for q,y in r['trace']:
            assert y==run(gold,strings[q])^int(rng.random()<.05)
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        examples = [(words[q],y) for q,y in r['trace']]
        for a in ('I','32','128','512'):
            rec = r[a]
            data = bytes.fromhex(rec['bank'])
            if a=='I':
                def loss(u,n):
                    return sum(run(u,strings[q])!=y for q,y in r['trace'][:n])
                pool = [data[j:j+12] for j in range(0,len(data),12)]
                assert all(u[0]==loss(u[1:],36) for u in pool)
                assert max(u[0] for u in pool)<=pool[0][0]+1
                raw = min((u[1:] for u in pool),key=lambda u:loss(u,48))
            else:
                pool = [data[j:j+10] for j in range(0,len(data),10)]
                assert len(set(pool))==len(pool)==int(a)
                scores = [fit(t,examples) for t in pool]
                losses = [x for x,y in scores]
                assert losses==sorted(losses)
                raw = pool[0]+bytes([scores[0][1]])
            assert raw.hex()==rec['model'] and equivalent(raw,gold)==rec['exact']
            labels = bytes(run(raw,w) for w in test)
            assert labels.hex()==rec['labels']
            assert sum(x==y for x,y in zip(labels,truth))==rec['correct']
assert i==383
print('Verified 1536 final banks and products, 196608 predictions')
