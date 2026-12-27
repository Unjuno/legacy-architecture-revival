"""Scalar verification by endpoint counts and partition refinement."""
from itertools import product
import json
from pathlib import Path
import random
import sys
from test_r310 import run,equivalent

words = [w for n in range(9) for w in product((0,1),repeat=n)]


def minimal(t,mask):
    labels = [(mask>>i)&1 for i in range(5)]
    for _ in range(4):
        sig = [(labels[i],labels[t[2*i]],labels[t[2*i+1]]) for i in range(5)]
        labels = [sig.index(x) for x in sig]
    return len(set(labels))==5


def scores(t,trace):
    counts = [[0,0] for _ in range(5)]
    for q,y in trace:
        h = 0
        for bit in words[q]:
            h = t[2*h+bit]
        counts[h][y] += 1
    w = [19**sum(c[(mask>>i)&1] for i,c in enumerate(counts)) for mask in range(32)]
    valid = [v if minimal(t,k) else 0 for k,v in enumerate(w)]
    return w,valid


root = Path(sys.argv[1])
with open('results/r327_retry/tasks.jsonl') as f,(root/'tasks.jsonl').open() as g:
    subset = (r for i,r in enumerate(map(json.loads,f)) if i%448>=256)
    for i,(r,row) in enumerate(zip(subset,map(json.loads,g),strict=True)):
        assert r['key']==row['key']
        data = bytes.fromhex(row['bank'])
        bank = [data[j:j+10] for j in range(0,len(data),10)]
        assert len(set(bank))==len(bank)==32
        for t in bank:
            order = [0]
            for state in order:
                for v in t[2*state:2*state+2]:
                    if v not in order:
                        order.append(v)
            assert order==list(range(5))
        all_masks,valid = zip(*(scores(t,r['trace']) for t in bank))
        losses = list(map(max,all_masks))
        assert losses==sorted(losses,reverse=True)
        rng = random.Random(r['key']+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        t,b = r['gold']
        gold = t+[b]
        truth = [run(gold,w) for w in test]
        for a in 'BEM':
            rec = row[a]
            weights = valid if a=='M' else all_masks
            totals = losses if a=='B' else list(map(sum,weights))
            if a!='B':
                assert totals==rec['totals']
            assert rec['fallback']==(max(totals)==0)
            if rec['fallback']:
                weights,totals = all_masks,losses
            k = totals.index(max(totals))
            model = bank[k]+bytes([weights[k].index(max(weights[k]))])
            assert model.hex()==rec['model'] and equivalent(model,gold)==rec['exact']
            labels = bytes(run(model,w) for w in test)
            assert labels.hex()==rec['labels']
            assert sum(x==y for x,y in zip(labels,truth))==rec['correct']
assert i==575
print('Verified 589824 mask scores, 1728 products and 221184 predictions')
