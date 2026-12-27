"""Recover every minimum by explicit mask disagreement and audit choices."""
import json
from pathlib import Path
import random
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r181 import m


def labels(body,words):
    h = np.zeros((len(body),len(words)),int)
    for col in zip(*words,strict=True):
        h = body[np.arange(len(body))[:,None],2*h+np.array([x=='b' for x in col])]
    return (body[:,10,None]>>h)&1


def audit(row,r,weights):
    assert row['key']==r['key']
    probes,test = [],[]
    for offset,dest in [(800000000,probes),(900000000,test)]:
        rng = random.Random(r['key']+offset)
        dest.extend(''.join(rng.choices('ab',k=70)) for _ in range(128))
    t,b = row['gold']
    gold = np.array([t+[b]])
    truth = labels(gold,test)[0]
    assert bytes(truth.astype('uint8')).hex()==r['truth']
    w,v,bias,c = weights
    x = np.zeros(511,np.float32)
    for q,y in row['trace']:
        x[q] = 1 if y else -1
    z = np.maximum(x@w+bias,0)@v+c
    for a in 'BAEL':
        raw = bytes.fromhex(row['data'][a]['pool'])
        pool = np.frombuffer(raw,np.uint8).reshape(-1,11)[:1020]
        assert len(set(map(bytes,pool[:,:10])))==1020
        err = np.zeros((len(pool),30),np.uint8)
        for q,y in row['trace']:
            h = np.zeros(len(pool),int)
            for ch in m.WORDS[q]:
                h = pool[np.arange(len(pool)),2*h+int(ch=='b')]
            err += ((np.arange(1,31)>>h[:,None])&1)!=y
        i,k = np.where(err==err.min())
        body = pool[i].copy()
        body[:,10] = k+1
        assert body.tobytes().hex()==r[a]['ties']
        slots = np.column_stack((body[:,:10],(body[:,10,None]>>np.arange(5))&1))
        structural = sum((col[:,None]==col).sum(1) for col in slots.T)
        votes = labels(body,probes)
        behavioral = np.where(votes,votes.sum(0),len(i)-votes.sum(0)).sum(1)
        neural = [sum(float(z[5*j+int(t[j])]) for j in range(10))+
                  sum(float(z[50+j]) for j in range(5) if t[10+j]) for t in slots]
        for s,idx in zip('FSVN',[0,structural.argmax(),behavioral.argmax(),np.argmax(neural)]):
            rec = r[a]['choices'][s]
            assert idx==rec['index'] and bytes(body[idx]).hex()==rec['table']
            assert rec['exact']==bool(np.array_equal(body[idx],gold[0]))
        selected = np.array([list(bytes.fromhex(c['table'])) for c in r[a]['choices'].values()])
        for pred,item in zip(labels(selected,test),r[a]['choices'].values()):
            assert bytes(pred.astype('uint8')).hex()==item['labels']
            assert int((pred==truth).sum())==item['correct']


with open('results/r294/tasks.jsonl') as src,(Path(sys.argv[1])/'tasks.jsonl').open() as dst:
    for i,(row,r) in enumerate(zip(map(json.loads,src),map(json.loads,dst),strict=True)):
        if i%128==0:
            with np.load(f'results/r181/{18101+i//128}.npz') as f:
                weights = tuple(f[f'arr_{k}'] for k in range(4))
        audit(row,r,weights)
assert i==383
print('1536 tie sets and 6144 selections verified')
