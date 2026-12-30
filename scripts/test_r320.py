"""Independent split, observation, product and output audit."""
import itertools
import json
from pathlib import Path
import random
import sys
import numpy as np

words = [''.join(x) for n in range(9) for x in itertools.product('ab',repeat=n)]
with np.load('results/r181/train.npz') as z:
    seen = set(map(tuple,z['y'][:,:50].reshape(-1,10,5).argmax(2)))
for path in ['r282_retry/runs','r285/inputs','r286/B/inputs','r291/tasks',
             'r292/tasks','r293/tasks','r294/tasks','r222/tasks','r298/tasks','r300/tasks','r313/tasks','r315/tasks']:
    with open('results/'+path+'.jsonl') as src:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
for seed in range(22601,22604):
    seen.update(tuple(t) for t,b in json.loads(Path(f'results/r226/{seed}.json').read_text())['tasks'])

from test_r310 import equivalent,run

with open('results/r317/batches.jsonl') as src:
    for group in map(json.loads,src):
        seen.update(tuple(r['gold'][0]) for r in group['tasks'])
with open('results/r318/batches.jsonl') as src:
    for group in map(json.loads,src):
        seen.update(tuple(r['gold'][0]) for r in group['tasks'])

root = Path(sys.argv[1])
assert len(seen)==json.loads((root/'meta.json').read_text())['excluded']
for i,r in enumerate(map(json.loads,(root/'tasks.jsonl').read_text().splitlines())):
    key = r['key']
    t,b = r['gold']
    assert key==(32001+i//384)*1000+i%384 and tuple(t) not in seen
    seen.add(tuple(t))
    gold = t+[b]
    bank = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)
    n,w = r['n'],r['w']
    assert len(bank)==w and n==sum(bank[:,0]<=int(bank[0,0])+1)
    h = np.zeros((511,w),np.uint8)
    for q in range(1,511):
        h[q] = bank[np.arange(w),1+2*h[(q-1)//2]+(q-1)%2]
    votes = (bank[:,11]>>h)&1
    qs,ys = np.array(r['trace']).T
    rng = random.Random(key)
    for q,y in r['trace']:
        assert y==run(gold,words[q])^int(rng.random()<.05)
    assert np.array_equal((votes[qs]!=ys[:,None]).sum(0),bank[:,0])
    rng = random.Random(key+900000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    truth = [run(gold,x) for x in test]
    for a,rec in r['arms'].items():
        noise = random.Random(key+620000000)
        size = w if a=='W' else n
        loss = bank[:size,0].astype(int)
        available = set(range(511))-set(qs)
        for q,y,k in r['W' if a=='W' else 'N']['steps']:
            available.remove(q)
            assert y==run(gold,words[q])^int(noise.random()<.05)
            loss += votes[q,:size]!=y
            assert k==loss.argmin()
        assert len(available)==463
        finalists = np.flatnonzero(loss==loss.min())
        if a!='W':
            assert len(finalists)==r['ties']
        if a in 'TR' and len(finalists)>1:
            q,y = rec['extra']
            order = list(range(511))
            random.Random(key+320000000).shuffle(order)
            counts = votes[:,finalists].sum(1,dtype=int)
            expected = max(order,key=lambda j:min(counts[j],len(finalists)-counts[j])) if a=='T' else order[0]
            assert q==expected and y==run(gold,words[q])^int(noise.random()<.05)
            k = min(finalists,key=lambda j:votes[q,j]!=y)
        else:
            assert rec['extra']==[]
        model = bytes(bank[k,1:])
        assert rec['index']==k and model.hex()==rec['model'] and equivalent(model,gold)==rec['exact']
        labels = bytes(run(model,x) for x in test)
        assert labels.hex()==rec['labels'] and sum(x==y for x,y in zip(labels,truth))==rec['correct']
assert i==1151
print('Verified 1152 splits and tie decisions, 4608 products, 589824 labels')
