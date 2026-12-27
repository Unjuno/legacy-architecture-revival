"""Full-bank check using independent binary prefix traversal."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import run,equivalent


def word(code):
    return ''.join('ab'[int(b)] for b in bin(code+1)[3:])


def votes(bank,extra):
    idx = np.arange(1024)
    states = np.zeros((511,1024),np.uint8)
    for d in range(1,9):
        parent = states[2**(d-1)-1:2**d-1]
        for bit in range(2):
            states[2**d-1+bit:2**(d+1)-1:2] = bank[idx,1+2*parent+bit]
    suffix = np.asarray(extra)
    h = states[255+(suffix>>8)]
    for bit in range(7,-1,-1):
        h = bank[idx,1+2*h+((suffix>>bit)&1).astype(np.uint8)[:,None]]
    return (bank[:,11]>>np.vstack((states,h)))&1


seen = set()
for name in ('r343','r346'):
    with gzip.open('results/'+name+'/tasks.jsonl.gz','rt') as f:
        seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
with gzip.open(Path(sys.argv[1])/'tasks.jsonl.gz','rt') as f:
    for i,r in enumerate(map(json.loads,f)):
        key = r['key']
        assert key==(34701+i//384)*10000+i%384
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        bank = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
        extra = random.Random(key+347000000).sample(range(65536),475)
        v = votes(bank,extra)
        short = list(range(511))
        random.Random(key+610000000).shuffle(short)
        noise = random.Random(key)
        initial = np.zeros(1024,int)
        for q,y in r['prefix']:
            assert y==run(gold,word(q))^int(noise.random()<.05)
            initial += v[q]!=y
            short.remove(q)
        assert len(short)==475 and np.array_equal(initial,bank[:,0])
        rng = random.Random(key+348000000)
        merged = []
        for j,q in enumerate(short):
            first = rng.randrange(2)
            merged.extend([q,511+j] if first else [511+j,q])
        flips = [int(noise.random()<.05) for _ in range(12)]
        for arm,order in [('S',short),('M',merged[:475]),('E',merged)]:
            loss = initial.copy()
            rec = r[arm]
            for (w,y),flip in zip(rec['trace'],flips,strict=True):
                gap = loss-loss.min()
                cols = np.flatnonzero(gap<=1)
                weights = np.where(gap[cols]==0,19,1)
                margin = abs(2*(v[:,cols]@weights)-weights.sum())
                q = order.pop(margin[order].argmin())
                assert w==word(q if q<511 else 65535+extra[q-511])
                assert y==run(gold,w)^flip
                loss += v[q]!=y
            table = bytes(bank[loss.argmin(),1:])
            assert table.hex()==rec['model'] and equivalent(table,gold)==rec['exact']
            labels = bytes(run(table,w) for w in test)
            assert labels.hex()==rec['labels']
            assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
assert i==1151
print('Verified 3456 policies and products, 442368 labels')
