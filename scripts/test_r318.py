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

root = Path(sys.argv[1])
assert len(seen)==json.loads((root/'meta.json').read_text())['excluded']
for i,batch in enumerate(map(json.loads,(root/'batches.jsonl').read_text().splitlines())):
    base = (31801+i//12)*1000+32*(i%12)
    scores = {}
    routes = batch['routes']
    assert len(batch['tasks'])==32
    for j,r in enumerate(batch['tasks']):
        key = r['key']
        t,b = r['gold']
        assert key==base+j and tuple(t) not in seen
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
        if n+64<=w:
            scores[j] = sum(
                361 if int(v)==int(bank[0,0]) else 19 for v in bank[:n,0])
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,x) for x in test]
        for a,arm in r['arms'].items():
            size = n+64 if j in routes[a]['wide'] else n
            assert size==arm['size']
            ref = r['arms']['W' if size>n else 'N']
            assert arm['steps']==ref['steps'] and arm['model']==ref['model']
            noise = random.Random(key+620000000)
            available = set(range(511))-set(qs)
            loss = bank[:size,0].astype(int)
            assert len(arm['steps'])==8
            for q,y,k in arm['steps']:
                available.remove(q)
                assert y==run(gold,words[q])^int(noise.random()<.05)
                loss += votes[q,:size]!=y
                assert k==loss.argmin()
            model = bytes(bank[k,1:])
            assert model.hex()==arm['model'] and equivalent(model,gold)==arm['exact']
            labels = bytes(run(model,x) for x in test)
            assert labels.hex()==arm['labels']
            assert sum(x==y for x,y in zip(labels,truth))==arm['correct']
    for a in 'HL':
        assert routes[a]['scores']=={str(k):v for k,v in scores.items()}
        assert routes[a]['wide']==sorted(scores,key=scores.get,reverse=a=='L')[:8]
    assert routes['R']['wide']==random.Random(base+318000000).sample(list(scores),min(8,len(scores)))
    assert routes['N']['wide']==[] and routes['W']['wide']==list(scores)
assert i==35
print('Verified 36 allocations, 1152 splits, 5760 products and 737280 labels')
