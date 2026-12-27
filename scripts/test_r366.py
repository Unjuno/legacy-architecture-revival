"""Rebuild labels, product comparisons and independent slot decoder."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r353 import decode
from test_r310 import run,equivalent


def verify(root):
    with gzip.open('results/r365/tasks.jsonl.gz','rt') as f:
        old = list(map(json.loads,f))
    rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
    assert len(rows)==384
    for i,(r,z) in enumerate(zip(old,rows,strict=True)):
        if i%128==0:
            with np.load(f'results/r355/S{35501+i//128}.npz') as f:
                net = tuple(f.values())
        assert r['key']==z['key']
        rng = random.Random(z['key']+966000000)
        words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        t,b = r['gold']
        gold = t+[b]
        truth = bytes(run(gold,w) for w in words)
        assert z['M']['model']==decode(r['L']['trace'],net).hex()
        assert z['C']['model']==z['T']['model']==r['L']['model']
        assert z['N']['labels']==z['T']['labels']
        for a in 'CMTN':
            rec = z[a]
            assert len(rec['execute'])==7 and min(rec['execute'])>0
            model = bytes.fromhex(rec['model'] or z['T']['model'])
            labels = bytes(run(model,w) for w in words)
            assert labels.hex()==rec['labels']
            rec['exact'] = equivalent(model,gold)
            rec['accuracy'] = sum(x==y for x,y in zip(labels,truth))/128
    return rows,old


if __name__=='__main__':
    verify(Path(sys.argv[1]))
    print('Verified 384 neural decodes, 1536 product checks and 196608 labels')
