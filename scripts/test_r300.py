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
             'r292/tasks','r293/tasks','r294/tasks','r222/tasks','r298/tasks']:
    with open('results/'+path+'.jsonl') as src:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,src))
for seed in range(22601,22604):
    seen.update(tuple(t) for t,b in json.loads(Path(f'results/r226/{seed}.json').read_text())['tasks'])

with (Path(sys.argv[1])/'tasks.jsonl').open() as src:
    for i,r in enumerate(map(json.loads,src)):
        key = r['key']
        assert key==(30001+i//128)*1000+i%128
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = np.array(t+[b])
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        qs,ys = map(list,zip(*r['trace']))
        assert len(set(qs))==len(qs)==40
        from test_r250 import student
        body = np.frombuffer(bytes.fromhex(r['body']),np.uint8).reshape(-1,11)
        pool = np.vstack((body,gold))
        votes = np.hstack([all_labels(pool,words[2**j-1:2**(j+1)-1]) for j in range(9)])
        rng = random.Random(key)
        assert [int(votes[-1,q])^int(rng.random()<.05) for q in qs]==ys
        loss = (votes[:-1,qs]!=ys).sum(1)
        assert np.array_equal(loss-loss.min(),np.arange(len(body))>=r['n'])
        avail = sorted(set(range(511))-set(qs))
        random.Random(key+610000000).shuffle(avail)
        rng = random.Random(key+620000000)
        assert len(r['steps'])==9
        labels = all_labels(pool,test)
        assert labels[-1].astype('uint8').tobytes().hex()==r['truth']
        for j,s in enumerate(r['steps']):
            ids = sorted(range(len(loss)),key=loss.__getitem__)[:16]
            best = loss[ids[0]]
            assert s['gap']==(int(loss[ids[1]]-best) if len(ids)>1 else None)
            weights = [19**int(loss[ids[-1]]-loss[k]) for k in ids]
            total = sum(weights)
            direct = bytes(body[ids[0]])
            bank = (bytes(2)+direct if 2*weights[0]>total else
                    len(ids).to_bytes(2,'little')+total.to_bytes(8,'little')+
                    b''.join(bytes(body[k])+w.to_bytes(8,'little') for w,k in zip(weights,ids)))
            assert bank.hex()==s['bank'] and direct.hex()==s['direct']
            compiled = student(key,bank)
            assert compiled.hex()==s['compiled']
            for name,tbl in [('direct',direct),('compiled',compiled)]:
                idx = next(k for k in ids if bytes(body[k])==tbl)
                rec = s[name+'_eval']
                assert rec['labels']==labels[idx].astype('uint8').tobytes().hex()
                assert rec['correct']==int((labels[idx]==labels[-1]).sum())
                assert len(rec['times'])==2 and min(rec['times'])>0
            if j==8:
                break
            v = votes[:-1]
            margin = 19*(2*v[loss==best]-1).sum(0)+(2*v[loss==best+1]-1).sum(0)
            q = min(avail,key=lambda k:abs(margin[k]))
            avail.remove(q)
            y = int(votes[-1,q])^int(rng.random()<.05)
            assert (q,y)==(s['q'],s['y'])
            loss += v[:,q]!=y
assert i==383
print('Verified 3456 prefix banks, compilations, gaps and 6912 prediction vectors')
