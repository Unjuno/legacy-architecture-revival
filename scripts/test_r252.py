"""Reconstruct queries by breadth-first traversal and exact integer losses."""
import json
from pathlib import Path
import random
import struct
import sys

from test_r250 import student
from r251_exact import count

root = Path(sys.argv[1])
records = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(records)==60
tasks = {t['key']:t for t in map(json.loads,open('results/r249/tasks/runs.jsonl'))}
prior = {r['key']:r for r in map(json.loads,open('results/r250/inputs.jsonl')) if len(r['model']['j'])>26}
assert [r['key'] for r in records]==list(prior)


def bfs(t):
    states = [0]
    for k in range(255):
        i = states[k]*2
        states.extend(t[i:i+2])
    return [(t[10]>>s)&1 for s in states]


for r in records:
    key = r['key']
    t,mask = tasks[key]['gold']
    target = t+[mask]
    truth = bfs(target)
    bank = bytes.fromhex(prior[key]['model']['j'])
    pairs = list(struct.iter_unpack('<11sQ',bank[10:]))
    pred = [bfs(t) for t,w in pairs]
    rng = random.Random(key)
    noise = [rng.random()<.05 for _ in range(52)][48:]
    for name in ('active','uniform','stop'):
        log = r[name]
        rng = random.Random(key+920000000)
        loss = [12-next(i for i in range(13) if w==19**i) for t,w in pairs]
        assert len(log['trace'])==(0 if name=='stop' else 4)
        for j,(q,y) in enumerate(log['trace']):
            weights = [19**(max(loss)-x) for x in loss]
            if name=='active':
                margins = [abs(sum(w*(2*b-1) for w,b in zip(weights,col))) for col in zip(*pred)]
                assert q==margins.index(min(margins))
            else:
                assert q==rng.randrange(511)
            assert y==truth[q]^noise[j]
            loss = [x+(p[q]!=y) for x,p in zip(loss,pred)]
        ids = [i for i in sorted(range(16),key=loss.__getitem__) if loss[i]<=min(loss)+12]
        w = [19**(loss[ids[-1]]-loss[i]) for i in ids]
        data = struct.pack('<HQ',len(ids),sum(w))+b''.join(struct.pack('<11sQ',pairs[i][0],v) for i,v in zip(ids,w))
        expected = bytes(2)+pairs[ids[0]][0] if 2*w[0]>sum(w) else data
        assert expected.hex()==log['model']['j']
        compiled = student(key,data)
        assert compiled.hex()==log['model']['w']
        assert count(compiled,target,70)==log['hits']
print('Verified 480 responses, 180 banks and 180 compiled tables')
