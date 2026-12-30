"""Scalar audit of repair paths, distances, products and long words."""
import json
from pathlib import Path
import random
import sys
import numpy as np


def run(t,word):
    s = 0
    for ch in word:
        s = t[2*s+int(ch=='b')]
    return (t[10]>>s)&1


def equivalent(t,u):
    work = [(0,0)]
    seen = set()
    while work:
        i,j = work.pop()
        if (i,j) in seen:
            continue
        seen.add((i,j))
        if ((t[10]>>i)^(u[10]>>j))&1:
            return False
        work.extend((t[2*i+k],u[2*j+k]) for k in (0,1))
    return True


root = Path(sys.argv[1])
from itertools import permutations


def candidates(t):
    yield t
    for j in range(10):
        for k in range(5):
            x = list(t)
            x[j] = k
            if x!=t:
                yield x


def fit(t,examples):
    counts = [[0,0] for _ in range(5)]
    for word,y in examples:
        h = 0
        for bit in word:
            h = t[2*h+bit]
        counts[h][y] += 1
    return sum(map(min,counts)),sum(1<<i for i,(a,b) in enumerate(counts) if b>a)


with open('results/r300/tasks.jsonl') as f, (root/'tasks.jsonl').open() as g, open('results/r308/tasks.jsonl') as h:
    for i,(r,row,old) in enumerate(zip(map(json.loads,f),map(json.loads,g),map(json.loads,h),strict=True)):
        block = 30001+i//128
        if i%128==0:
            source = list(map(json.loads,Path(f'results/r307/{block}P.jsonl').read_text().splitlines()))
        key = row['key']
        src = source[i%128]
        assert key==r['key']==old['key']==src['key']==block*1000+i%128
        trace = r['trace']+[[s['q'],s['y']] for s in src['steps']]
        examples = [(list(map(int,bin(q+1)[3:])),y) for q,y in trace]
        edges,mask = r['gold']
        gold = edges+[mask]
        variants = []
        for perm in permutations(range(1,5)):
            p = (0,)+perm
            variants.append([p.index(edges[2*s+b]) for s in p for b in (0,1)])
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        for a in 'GB':
            data = row[a]
            initial = list(bytes.fromhex(data['initial']))
            t = initial[:10]
            if a=='G':
                assert bytes(t).hex()==old['P']['D']['model'][:20]
            assert data['canonical']==sum(x!=y for x,y in zip(t,edges))
            assert len(data['path'])==8
            for j,step in enumerate(data['path']):
                pool = list(candidates(t))
                fits = [fit(x,examples) for x in pool]
                losses = [x[0] for x in fits]
                if j==0:
                    assert losses==data['first'] and fits[0][1]==initial[-1]
                    assert data['distance']==[min(sum(u!=v for u,v in zip(x,y)) for y in variants) for x in pool]
                k = losses.index(min(losses))
                t = pool[k]
                assert (k,losses[k])==(step['move'],step['loss'])
                assert bytes(t+[fits[k][1]]).hex()==step['model']
            for phase,u in [('before',initial),('after',t+[fits[k][1]])]:
                labels = bytes(run(u,w) for w in test)
                assert labels.hex()==data[phase]['labels']
                assert sum(x==y for x,y in zip(labels,truth))==data[phase]['correct']
                assert equivalent(u,gold)==data[phase]['exact']
assert i==383
print('Verified 6144 rounds, 31488 distances, 1536 products and 196608 labels')
