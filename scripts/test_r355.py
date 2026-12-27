"""Scalar verification of frozen-data fit and fresh generalization."""
import gzip
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r353 import decode
from test_r310 import run, equivalent


def load(path):
    with gzip.open(path/'tasks.jsonl.gz','rt') as f:
        return list(map(json.loads,f))


def word(q):
    return bin(q+1)[3:].translate(str.maketrans('01','ab'))


def errors(raw,trace):
    return sum(run(raw,word(q))!=y for q,y in trace)


def check(root):
    old = load(Path('results/r354'))
    seen = {tuple(r['gold'][0]) for r in old}
    assert len(seen)==4864
    test = load(root)
    assert len(test)==768
    for i,r in enumerate(test):
        seed = 35501+i//256
        if i%256==0:
            nets = {}
            for a in 'ST':
                name = a+str(seed)
                with np.load(root/f'{name}.npz') as f:
                    nets[a] = tuple(f.values())
                if a=="S":
                    with np.load(f"results/r354/C{seed-100}.npz") as old_net:
                        assert all(np.array_equal(x,y) for x,y in zip(nets[a],old_net.values(),strict=True))
                raw = (root/f'{name}.bin').read_bytes()
                assert raw==b''.join(decode(row['C'],nets[a]) for row in old[:4096])
        key = r['key']
        assert key==seed*10000+i%256
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        noise = random.Random(key)
        assert len(set(q for q,y in r['C']))==len(r['C'])==48
        for q,y in r['C']:
            w = word(q)
            assert 0<=q<511 and y==run(gold,w)^int(noise.random()<(.09 if len(w)>6 else .01))
        rng = random.Random(key+955000000)
        words = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = bytes(run(gold,w) for w in words)
        for a in 'STB':
            p = r['pred'][a]
            raw = bytes.fromhex(p['model'])
            if a!='B':
                assert raw==decode(r['C'],nets[a])
            assert p['exact']==equivalent(raw,gold)
            assert p['edges']==(list(raw[:10])==t)
            labels = bytes(run(raw,w) for w in words)
            assert labels.hex()==p['labels']
            assert p['correct']==sum(x==y for x,y in zip(labels,truth))
    print('Verified 24576 training and 1536 test decodes, 2304 products and 294912 labels')


if __name__=='__main__':
    check(Path(sys.argv[1]))
