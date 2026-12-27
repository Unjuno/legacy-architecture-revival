"""Scalar checks for data separation, BFS order and execution."""
from itertools import product
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import run,equivalent

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
root = Path(sys.argv[1])
with open('results/r324/tasks.jsonl') as src:
    rows = list(map(json.loads,src))
seen = {tuple(r['gold'][0]) for r in rows}
for seed in range(32701,32704):
    with np.load(root/f'{seed}.npz') as data:
        for x,t,b in zip(data['x'],data['edges'],data['masks'],strict=True):
            assert tuple(t) not in seen
            seen.add(tuple(t))
            assert np.count_nonzero(x)==48 and set(x)<={-1,0,1}
assert len(seen)==1536+3*4096
with (root/'tasks.jsonl').open() as src:
    for i,(r,old) in enumerate(zip(map(json.loads,src),
                                   (r for j,r in enumerate(rows) if j%512>=64),strict=True)):
        key = r['key']
        assert key==old['key'] and r['gold']==old['gold']
        t,b = r['gold']
        gold = t+[b]
        rng = random.Random(key)
        assert r['trace'][:36]==old['A']['trace'][:36]
        assert len({q for q,y in r['trace']})==len(r['trace'])==48
        for q,y in r['trace']:
            assert y==run(gold,words[q])^int(rng.random()<.05)
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        bank = bytes.fromhex(old['A']['bank'])
        def score(u):
            return sum(run(u,words[q])!=y for q,y in r['trace'])
        assert min((bank[j+1:j+12] for j in range(0,len(bank),12)),key=score).hex()==r['C']['model']
        for a in 'IPC':
            rec = r[a]
            model = bytes.fromhex(rec['model'])
            order = [0]
            for state in order:
                for v in model[2*state:2*state+2]:
                    if v not in order:
                        order.append(v)
            assert order==list(range(5)) and len(model)==11 and model[-1]<32
            assert equivalent(model,gold)==rec['exact']
            labels = bytes(run(model,w) for w in test)
            assert labels.hex()==rec['labels']
            assert sum(x==y for x,y in zip(labels,truth))==rec['correct']
        assert r['P']['model'][-2:]==r['I']['model'][-2:]
        for pred,teacher,target in zip(bytes.fromhex(r['P']['model'])[:10],r['O'],t,strict=True):
            assert pred==teacher
            if pred!=target:
                break
assert i==1343
print('Checked 12288 training graphs, 4032 products and 516096 predictions')

# One-sided noisy traces are valid. Reconstruct every signed answer.
panel = [q for q,y in rows[0]['A']['trace'][:24]]
other = sorted(set(range(511))-set(panel))
for seed in range(32701,32704):
    with np.load(root/f'{seed}.npz') as data:
        for i,(x,t,b) in enumerate(zip(data['x'],data['edges'],data['masks'],strict=True)):
            key = seed*10000+i
            qs = panel+random.Random(key+1000000).sample(other,16)[:12]
            qs += random.Random(key+326000000).sample(sorted(set(range(511))-set(qs)),12)
            rng = random.Random(key)
            model = list(map(int,t))+[int(b)]
            for q in qs:
                assert x[q]==2*(run(model,words[q])^int(rng.random()<.05))-1
print('Checked 589824 noisy training observations')
