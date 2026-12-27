"""Independent direct counts, adaptive choices and transcript cross-replay."""
import itertools
import json
from pathlib import Path
import random
import sys
import numpy as np

words = [''.join(x) for n in range(9) for x in itertools.product('ab',repeat=n)]


def all_labels(pool,inputs):
    h = np.zeros((len(pool),len(inputs)),int)
    for chars in zip(*inputs,strict=True):
        h = pool[np.arange(len(pool))[:,None],2*h+np.array([ch=='b' for ch in chars])]
    return (pool[:,10,None]>>h)&1


with np.load('results/r181/train.npz') as z:
    seen = set(map(tuple,z['y'][:,:50].reshape(-1,10,5).argmax(2)))
for path in ['r282_retry/runs','r285/inputs','r286/B/inputs','r291/tasks',
             'r292/tasks','r293/tasks','r294/tasks','r222/tasks']:
    with open('results/'+path+'.jsonl') as src:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
for seed in range(22601,22604):
    seen.update(tuple(t) for t,b in json.loads(Path(f'results/r226/{seed}.json').read_text())['tasks'])

with (Path(sys.argv[1])/'tasks.jsonl').open() as src:
    for i,r in enumerate(map(json.loads,src)):
        key = r['key']
        assert key==(29801+i//128)*1000+i%128
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = np.array(t+[b])
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        qs,ys = map(list,zip(*r['trace']))
        assert len(set(qs))==len(qs)==40
        for a,bank in r['data'].items():
            body = np.frombuffer(bytes.fromhex(bank['body']),np.uint8).reshape(-1,11)
            pool = np.vstack((body,gold))
            votes = np.hstack([all_labels(pool,words[2**j-1:2**(j+1)-1]) for j in range(9)])
            assert bank['covered']==bool((body==gold).all(1).any())
            rng = random.Random(key)
            assert [int(votes[-1,q])^int(rng.random()<.05) for q in qs]==ys
            initial = (votes[:-1,qs]!=ys).sum(1)
            assert np.array_equal(initial-initial.min(),np.arange(len(body))>=bank['n'])
            avail = sorted(set(range(511))-set(qs))
            random.Random(key+610000000).shuffle(avail)
            rng = random.Random(key+620000000)
            loss = initial.copy()
            assert len(bank['steps'])==8
            for step in bank['steps']:
                best = loss.min()
                v = votes[:-1]
                margin = 19*(2*v[loss==best]-1).sum(0)+(2*v[loss==best+1]-1).sum(0)
                q = min(avail,key=lambda k:abs(margin[k]))
                avail.remove(q)
                y = int(votes[-1,q])^int(rng.random()<.05)
                loss += v[:,q]!=y
                assert (q,y,loss.argmin())==(step['q'],step['y'],step['index'])
            labels = all_labels(pool,test)
            assert labels[-1].astype('uint8').tobytes().hex()==r['truth']
            for k,policy in r['data'].items():
                loss = initial.copy()
                for step in policy['steps']:
                    loss += votes[:-1,step['q']]!=step['y']
                idx = loss.argmin()
                rec = bank['replay'][k]
                assert rec['index']==idx and rec['exact']==bool((body[idx]==gold).all())
                assert rec['labels']==labels[idx].astype('uint8').tobytes().hex()
                assert rec['correct']==int((labels[idx]==labels[-1]).sum())
assert i==383
print('Verified fresh topologies, 9216 adaptive choices and 3456 replays')
