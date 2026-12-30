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
             'r292/tasks','r293/tasks','r294/tasks','r222/tasks','r298/tasks','r300/tasks','r313/tasks','r315/tasks','r320/tasks']:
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
sensitivity = []


def choose(loss,options,split):
    margin = np.zeros(511,int)
    for d,weight in ([(0,1)] if split else [(0,19),(1,1)]):
        cols = np.flatnonzero(loss==loss.min()+d)
        margin += weight*(2*votes[:,cols].sum(1,dtype=int)-len(cols))
    return options[abs(margin[options]).argmin()]


def replay(a,f8,f9):
    tied = np.flatnonzero(loss==loss.min())
    if len(tied)>1 and a in 'FR':
        q = choose(loss,order,True) if a=='F' else order[0]
        y = run(gold,words[q])^f8
        return min(tied,key=lambda j:votes[q,j]!=y),[[q,y]]
    q = standard
    y = run(gold,words[q])^f8
    final = loss+(votes[q]!=y)
    extra = [[q,y]]
    tied = np.flatnonzero(final==final.min())
    if a=='T' and len(tied)>1:
        q = choose(final,order,True)
        y = run(gold,words[q])^f9
        extra.append([q,y])
        return min(tied,key=lambda j:votes[q,j]!=y),extra
    return final.argmin(),extra


for i,r in enumerate(map(json.loads,(root/'tasks.jsonl').read_text().splitlines())):
    key = r['key']
    t,b = r['gold']
    assert key==(32101+i//384)*1000+i%384 and tuple(t) not in seen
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
    for q,y,k in r['steps']:
        assert choose(loss,available,False)==q
        available.remove(q)
        assert y==run(gold,words[q])^int(noise.random()<.05)
        loss += votes[q]!=y
        assert k==loss.argmin()
    assert len(available)==464 and r['ties']==sum(loss==loss.min())
    standard = choose(loss,available,False)
    order = list(range(511))
    random.Random(key+320000000).shuffle(order)
    flips = tuple(int(noise.random()<.05) for _ in range(2))
    rng = random.Random(key+900000000)
    test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
    truth = [run(gold,x) for x in test]
    expected = {a:0 for a in 'NFRT'}
    for a in 'NFRT':
        arm = r['arms'][a]
        for pair in itertools.product([0,1],repeat=2):
            k,extra = replay(a,*pair)
            model = bytes(pool[k,1:])
            exact = equivalent(model,gold)
            expected[a] += int(exact)*19**(2-sum(pair))
            if pair==flips:
                assert k==arm['index'] and extra==arm['extra']
                assert model.hex()==arm['model'] and exact==arm['exact']
                labels = bytes(run(model,x) for x in test)
                assert labels.hex()==arm['labels'] and sum(x==y for x,y in zip(labels,truth))==arm['correct']
    sensitivity.append(dict(key=key,numerator=expected))
assert i==1151
print('Verified 1152 splits, 18432 conditional products and 589824 labels')
path = root/'noise.json'
if path.exists():
    assert json.loads(path.read_text())==sensitivity
else:
    path.write_text(json.dumps(sensitivity))
print({a:sum(r['numerator'][a] for r in sensitivity)/400 for a in 'NFRT'})
