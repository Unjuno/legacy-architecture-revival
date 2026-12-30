"""Verify labels, product equivalence, noise and graph separation independently."""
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
with np.load('results/r181/train.npz') as z:
    seen = set(map(tuple,z['y'][:,:50].reshape(-1,10,5).argmax(2)))
with open('results/r300/tasks.jsonl') as src:
    for i,r in enumerate(map(json.loads,src)):
        block = 30001+i//128
        if i%128==0:
            rows = {a:list(map(json.loads,(root/f'{block}{a}.jsonl').read_text().splitlines()))
                    for a in 'PRELD'}
            assert all(len(group)==128 for group in rows.values())
        key = r['key']
        assert key==1000*block+i%128
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = list(map(lambda w:run(gold,w),test))
        for a,group in rows.items():
            row = group[i%128]
            assert row['key']==key
            u = bytes.fromhex(row['model'])
            assert len(u)==11 and max(u[:10])<5 and u[-1]<32
            assert equivalent(gold,u)==row['exact']
            labels = bytes(run(u,w) for w in test)
            assert labels.hex()==row['labels']
            assert sum(x==y for x,y in zip(labels,truth))==row['correct']
            qs = {q for q,y in r['trace']}
            noise = random.Random(key+620000000)
            for step in row['steps']:
                q = step['q']
                assert 0<=q<511 and q not in qs
                qs.add(q)
                w = bin(q+1)[3:].replace('0','a').replace('1','b')
                assert step['y']==run(gold,w)^int(noise.random()<.05)
            assert len(qs)==48
            if a in 'PR':
                assert u.hex()==r['steps'][-1]['direct']
assert i==383
print('Verified 1920 models, 15360 adaptive or random answers and 245760 outputs')
