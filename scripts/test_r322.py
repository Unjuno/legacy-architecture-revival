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
             'r292/tasks','r293/tasks','r294/tasks','r222/tasks','r298/tasks','r300/tasks','r313/tasks','r315/tasks','r320/tasks','r321/tasks']:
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
    if i%1024==0:
        credit = 0
    key = r['key']
    t,b = r['gold']
    assert key==(32201+i//1024)*10000+i%1024 and tuple(t) not in seen
    seen.add(tuple(t))
    gold = t+[b]
    pool = np.frombuffer(bytes.fromhex(r['bank']),np.uint8).reshape(-1,12)
    n = r['n']
    assert len(pool)==n
    h = np.zeros((511,n),np.uint8)
    for q in range(1,511):
        h[q] = pool[np.arange(n),1+2*h[(q-1)//2]+(q-1)%2]
    votes = (pool[:,11]>>h)&1
    qs,ys = np.array(r['trace']).T
    rng = random.Random(key)
    for q,y in r['trace']:
        assert y==run(gold,words[q])^int(rng.random()<.05)
    loss = (votes[qs]!=ys[:,None]).sum(0)
    assert np.array_equal(loss,pool[:,0])
    available = sorted(set(range(511))-set(qs))
    random.Random(key+610000000).shuffle(available)
    noise = random.Random(key+620000000)
    stop = 8
    for j,(q,y) in enumerate(r['N']['steps']):
        if (loss<=loss.min()+8-j).sum()==1 and stop==8:
            stop = j
            assert loss.argmin()==r['C']['index']
        margin = np.zeros(511,int)
        for gap,weight in [(0,19),(1,1)]:
            cols = np.flatnonzero(loss==loss.min()+gap)
            margin += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
        assert q==available.pop(abs(margin[available]).argmin())
        assert y==run(gold,words[q])^int(noise.random()<.05)
        loss += votes[q]!=y
    assert len(r['N']['steps'])==8 and r['C']['steps']==r['N']['steps'][:stop]
    assert loss.argmin()==r['C']['index']==r['N']['index']
    finalists = np.flatnonzero(loss==loss.min())
    assert (len(finalists)>1)==r['tied']
    credit += 8-stop
    spend = credit>0 and r['tied']
    credit -= int(spend)
    assert credit==r['credit']>=0
    rng = random.Random(key+900000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    truth = [run(gold,w) for w in test]
    flip = int(noise.random()<.05)
    for a in 'NCTR':
        arm = r['arms'][a]
        k = finalists[0]
        if a in 'TR' and spend:
            q,y = arm['extra']
            order = list(range(511))
            random.Random(key+320000000).shuffle(order)
            counts = votes[:,finalists].sum(1,dtype=int)
            best = max(order,key=lambda x:min(counts[x],len(finalists)-counts[x]))
            assert q==(best if a=='T' else order[0])
            assert y==run(gold,words[q])^flip
            k = min(finalists,key=lambda j:votes[q,j]!=y)
        else:
            assert not arm['extra']
        model = bytes(pool[k,1:])
        assert k==arm['index'] and model.hex()==arm['model'] and equivalent(model,gold)==arm['exact']
        labels = bytes(run(model,w) for w in test)
        assert labels.hex()==arm['labels'] and sum(x==y for x,y in zip(labels,truth))==arm['correct']
assert i==3071
print('Verified 3072 graph splits, stop certificates and credit balances, 12288 products, 1572864 predictions')
