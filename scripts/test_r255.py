"""Check scalar breadth-first outputs and direct arbitrary-precision sums."""
import json
from pathlib import Path
import random
import struct
import sys
import time

import ctypes as ct
from test_r250 import student,predict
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

fn = ct.CDLL(sys.argv[3]).check255
fn.argtypes = [ct.c_char_p]*3+[ct.c_void_p]
rows = read(Path(sys.argv[1])/'runs.jsonl')
assert len(rows)==60 and rows.keys()==read('results/r254/runs.jsonl').keys()
for key,r in rows.items():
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

    bits = random.Random(key+930000000).choices([0,1],k=64*70)
    for name,length in [('long',70),('short',8),('balance',0)]:
        arm = r[name]
        loss = [prefix[i] for i in order]
        probes = bytes(predict(tables[i],bits[j:j+length]) for i in order[:256] for j in range(0,len(bits),70))
        for j,(q,b) in enumerate(arm['trace']):
            if length:
                output = (ct.c_uint64*5)()
                best = fn(bytes(loss[:256]),b''.join(ordered[:256]),probes,output)
                assert q==best
                assert arm['scores'][j]==[output[0]+(output[1]<<64),output[2]+(output[3]<<64),output[4]]
            assert b==truth[q]^flips[j]
            loss = [a+(o[q]!=b) for a,o in zip(loss,ordered)]
        a = arm
        width = 1024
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
print('Verified 480 utility decisions, 720 responses and 180 artifacts')
