"""Recompute votes using scalar endpoint propagation and direct integer sums."""
import json
from pathlib import Path
import random
import struct
import sys
from test_r250 import student
from r251_exact import count


def labels(table):
    states = [0]
    for j in range(255):
        i = 2*states[j]
        states.extend(table[i:i+2])
    return bytes((table[10]>>s)&1 for s in states)


def load(path):
    with open(path) as f:
        return {r['key']:r for r in map(json.loads,f)}


root = Path(sys.argv[1])
tasks = load('results/r249/tasks/runs.jsonl')
prior = load('results/r255/runs.jsonl')
rows = load(root/'runs.jsonl')
assert len(rows)==60 and rows.keys()==prior.keys()
for key,r in rows.items():
    t = tasks[key]
    prefix = t['trace']+t['B']['trace']+t['A']['trace']
    assert r['late']['trace']==prior[key]['balance']['trace']
    gold = bytes(t['gold'][0]+[t['gold'][1]])
    truth = labels(gold)
    rng = random.Random(key)
    flips = [rng.random()<.05 for _ in range(52)][48:]
    for name in ('early','late'):
        a = r[name]
        pool = bytes.fromhex(a['questions_pool'])
        assert len(pool)==256*12
        models = [pool[j+1:j+12] for j in range(0,len(pool),12)]
        assert a['available']==(gold in models)
        votes = list(map(labels,models))
        loss = [sum(v[q]!=b for q,b in prefix) for v in votes]
        assert loss==list(pool[::12])
        assert len(a['trace'])==4
        for j,(q,b) in enumerate(a['trace']):
            ceiling = max(loss)
            weights = [19**(ceiling-v) for v in loss]
            total = sum(weights)
            yes = [sum(w for w,x in zip(weights,col) if x) for col in zip(*votes)]
            assert q==max(range(511),key=lambda i:min(yes[i],total-yes[i]))
            assert b==truth[q]^flips[j]
            loss = [v+(o[q]!=b) for v,o in zip(loss,votes)]
        tables = list(map(bytes.fromhex,a['tables']))
        assert a['retained']==(gold in tables)
        for model,l in zip(tables,a['loss'],strict=True):
            v = labels(model)
            assert l==sum(v[q]!=b for q,b in prefix+a['trace'])
        w = [19**(max(a['loss'])-v) for v in a['loss']]
        bank = struct.pack('<HQ',len(w),sum(w))+b''.join(struct.pack('<11sQ',x,v) for x,v in zip(tables,w))
        table = student(key,bank)
        assert table.hex()==a['table'] and table==tables[a['choice']]
        assert count(table,gold,70)==a['hits'] and (table==gold)==a['exact']
print('Verified 480 adaptive questions and 120 final selections')
