"""Alternate scan backend, scalar replay of all observed words and ranks."""
import json
from pathlib import Path
import struct
import sys
import time

from test_r250 import predict, student

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r228 import library, scan

lib = library(sys.argv[2])
tasks = {r['key']:r for r in map(json.loads,open('results/r249/tasks/runs.jsonl'))}
rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').open()))
assert len(rows)==60
for r,ref in zip(rows,map(json.loads,open('results/r252/runs.jsonl')),strict=True):
    key = r['key']
    assert key==ref['key']
    t = tasks[key]
    pool = scan(lib,t['trace'],0)
    models = [bytes(p[1:]) for p in pool]

    def loss(table,trace):
        return sum(predict(table,map(int,bin(q+1)[3:]))!=a for q,a in trace)

    prefix = t['trace']+t['B']['trace']+t['A']['trace']
    scores = [loss(table,prefix) for table in models]
    ids = sorted(range(len(models)),key=scores.__getitem__)
    target = bytes(t['gold'][0]+[t['gold'][1]])
    assert r['target_index']==(ids.index(models.index(target)) if target in models else None)
    for p in ('active','uniform'):
        final = [scores[i]+loss(models[i],ref[p]['trace']) for i in ids]
        for n in (16,64,256,1024):
            a = r[p][str(n)]
            best = sorted(range(n),key=final.__getitem__)[:16]
            best = [i for i in best if final[i]<=final[best[0]]+12]
            assert best==a['ids'] and [final[i] for i in best]==a['loss']
            weights = [19**(final[best[-1]]-final[i]) for i in best]
            tables = [models[ids[i]] for i in best]
            bank = struct.pack('<HQ',len(best),sum(weights))+b''.join(
                struct.pack('<11sQ',x,v) for x,v in zip(tables,weights))
            stored = bytes(2)+tables[0] if 2*weights[0]>sum(weights) else bank
            assert a['bank']==stored.hex()
            chosen = student(key,bank)
            assert chosen.hex()==a['table'] and tables.index(chosen)==a['choice']
            assert a['included']==(target in tables) and a['exact']==(chosen==target)
    assert time.process_time()<360
print('Verified 480 ranks, banks and compiled artifacts')
