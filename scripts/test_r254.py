"""Check scalar breadth-first outputs and direct arbitrary-precision sums."""
import json
from pathlib import Path
import random
import struct
import sys
import time

from test_r250 import student
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r228 import library, scan


def labels(table):
    states = [0]
    for i in range(255):
        j = 2*states[i]
        states.extend(table[j:j+2])
    return bytes((table[10]>>s)&1 for s in states)


def read(name):
    with open(name) as f:
        return {r['key']:r for r in map(json.loads,f)}


lib = library(sys.argv[2])
tasks = read('results/r249/tasks/runs.jsonl')
old = read('results/r252/runs.jsonl')
prior = read('results/r253/runs.jsonl')
rows = read(Path(sys.argv[1])/'runs.jsonl')
assert len(rows)==60 and rows.keys()==prior.keys()
for key,r in rows.items():
    assert r['16']['trace']==old[key]['active']['trace']
    for width in ('16','1024'):
        for field in ('ids','loss','bank','table','hits'):
            assert r['16'][width][field]==prior[key]['active'][width][field]
    t = tasks[key]
    tables = [bytes(p[1:]) for p in scan(lib,t['trace'],0)]
    obs = t['trace']+t['B']['trace']+t['A']['trace']
    y = [labels(table) for table in tables]
    prefix = [sum(v[q]!=b for q,b in obs) for v in y]
    order = sorted(range(1024),key=prefix.__getitem__)
    ordered = [y[i] for i in order]
    target = bytes(t['gold'][0]+[t['gold'][1]])
    truth = labels(target)
    rng = random.Random(key)
    flips = [rng.random()<.05 for _ in range(52)][48:]
    for n in (16,64,256,1024):
        arm = r[str(n)]
        loss = [prefix[i] for i in order]
        assert len(arm['trace'])==4
        for j,(q,b) in enumerate(arm['trace']):
            ceiling = max(loss[:n])
            w = [19**(ceiling-a) for a in loss[:n]]
            total = sum(w)
            yes = [sum(v for v,bit in zip(w,col) if bit) for col in zip(*ordered[:n])]
            assert q==max(range(511),key=lambda i:min(yes[i],total-yes[i]))
            assert b==truth[q]^flips[j]
            loss = [a+(o[q]!=b) for a,o in zip(loss,ordered)]
        for width in (16,1024):
            a = arm[str(width)]
            ids = sorted(range(width),key=loss.__getitem__)[:16]
            ids = [i for i in ids if loss[i]<=loss[ids[0]]+12]
            assert ids==a['ids'] and [loss[i] for i in ids]==a['loss']
            weights = [19**(loss[ids[-1]]-loss[i]) for i in ids]
            models = [tables[order[i]] for i in ids]
            bank = struct.pack('<HQ',len(ids),sum(weights))+b''.join(
                struct.pack('<11sQ',x,v) for x,v in zip(models,weights))
            stored = bytes(2)+models[0] if 2*weights[0]>sum(weights) else bank
            assert a['bank']==stored.hex()
            chosen = student(key,bank)
            assert chosen.hex()==a['table'] and models.index(chosen)==a['choice']
            assert a['included']==(target in models) and a['exact']==(chosen==target)
    assert time.process_time()<360
print('Verified 960 questions and 480 final selections')
