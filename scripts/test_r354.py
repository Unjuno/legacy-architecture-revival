"""Independent scalar answers, slot decoding, and language comparison."""
import gzip
import json
from pathlib import Path
import random
import sys

import numpy as np
from test_r353 import decode
from test_r310 import run, equivalent


def check(root):
    seen = set()
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        for i,r in enumerate(map(json.loads,src)):
            key = r['key']
            t,b = r['gold']
            gold = t+[b]
            assert tuple(t) not in seen
            seen.add(tuple(t))
            train = i<4096
            assert key==(354000000+i if train else 354010000+(i-4096)//256*10000+i%256)
            for a in ('PLC' if train else 'C'):
                assert r[a][:36]==r['C'][:36]
                assert len(set(q for q,y in r[a]))==len(r[a])==48
                rng = random.Random(key)
                for q,y in r[a]:
                    word = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                    assert 0<=q<511 and y==run(gold,word)^int(rng.random()<(.09 if len(word)>6 else .01))
            if train:
                continue
            if i%256==0:
                nets = {}
                for a in 'PLC':
                    with np.load(root/f'{a}{key//10000}.npz') as data:
                        nets[a] = tuple(data.values())
            rng = random.Random(key+954000000)
            words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
            truth = bytes(run(gold,w) for w in words)
            for a in 'PLCB':
                p = r['pred'][a]
                raw = bytes.fromhex(p['model'])
                if a!='B':
                    assert raw==decode(r['C'],nets[a])
                assert p['exact']==equivalent(raw,gold)
                assert p['edges']==(list(raw[:10])==t)
                labels = bytes(run(raw,w) for w in words)
                assert labels.hex()==p['labels']
                assert p['correct']==sum(x==y for x,y in zip(labels,truth))
    assert len(seen)==4864
    print('Verified observations, 2304 decodes, 3072 products and 393216 labels')


if __name__=='__main__':
    check(Path(sys.argv[1]))
