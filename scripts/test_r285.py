"""Replay the three answers on R284 and independently check new query choices."""
from pathlib import Path
import json
import random
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r285 import acquire, load, exclusions, five_targets, other, panel, scan
from r254 import word_votes
from r251_exact import run
from r249_deploy import order


def records(p):
    with open(p) as f:
        yield from map(json.loads,f)


def top16(pool,loss):
    ids = np.lexsort((np.arange(len(loss)),loss))[:16]
    top = pool[ids]
    top[:,0] = loss[ids]
    return top.tobytes().hex()


def check(lib,r,weighted=False):
    trace = r['trace']
    key = r['source']
    assert len(trace)==43
    assert [q for q,_ in trace[:40]]==panel+random.Random(key+1000000).sample(other,16)
    gold = bytes([*r['gold'][0],r['gold'][1]])
    rng = random.Random(key)
    for q,y in trace:
        assert y==run(gold,bin(q+1)[3:])^int(rng.random()<.05)
    pool = scan(lib,trace[:40])
    votes = word_votes(pool)
    qs,ys = np.asarray(trace[:40]).T
    loss = (votes[:,qs]!=ys).sum(1)
    assert np.array_equal(loss,pool[:,0])
    for q,y in trace[40:]:
        ids = np.lexsort((np.arange(1024),loss))[:16]
        if weighted:
            scale = [19**(12-int(c)) if c<=12 else 0 for c in loss[ids]-loss[ids[0]]]
        else:
            scale = [1]*16
        margins = abs(2*(np.array(scale,dtype=np.int64)@votes[ids])-sum(scale))
        margins[votes[ids[0]]==votes[ids[1]]] = sum(scale)+1
        assert margins.min()<=sum(scale) and q==margins.argmin()
        loss += votes[:,q]!=y
    assert top16(pool,loss)==r['final']
    raw,_ = order(r['key'],0,'gjdc')
    words = raw.decode().translate(str.maketrans('ab','01'))
    assert bytes(run(gold,words[j:j+70]) for j in range(0,len(words),70)).hex()==r['truth']


if __name__=='__main__':
    root = Path(sys.argv[1])
    lib = load(sys.argv[2])
    old = records('results/r282_retry/runs.jsonl')
    for i,(r,x) in enumerate(zip(old,records('results/r284/43/inputs.jsonl'),strict=True)):
        trace,pool,loss,*_ = acquire(lib,r['key'],r['gold'])
        assert trace==r['arms']['0']['trace'][:43] and top16(pool,loss)==x['final']
    assert i==767
    print('Matched all 768 R284 prefixes',flush=True)
    seen = exclusions('r282',('r280','r281','r282','r282_retry'))
    rows = records(root/'inputs.jsonl')
    for seed in range(28501,28504):
        stream = five_targets(seed,seen)
        for i in range(768):
            t,a = next(stream)
            r = next(rows)
            assert r['source']==seed*10000+i and r['key']==(seed+10100)*1000+i
            assert r['gold']==[list(t),a]
            check(lib,r)
    assert next(rows,None) is None
    print('Verified all 2304 traces, losses, rankings and test labels')
