"""Check stored rankings, held-out predictions and a scalar exhaustive sample."""
import gzip
import json
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from test_r310 import run,equivalent


def votes(tables):
    assert tables.shape==(1024,11)
    assert tables[:,:10].max()<5 and tables[:,10].max()<31 and tables[:,10].min()>0
    states = np.zeros((511,1024),np.uint8)
    for depth in range(8):
        lo = 2**depth-1
        hi = 2*lo+1
        for bit in range(2):
            states[hi+bit:2*hi+1:2] = tables[np.arange(1024),2*states[lo:hi]+bit]
    return (tables[:,10]>>states)&1


root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
seen = set()
with gzip.open('results/r348/tasks.jsonl.gz','rt') as f:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
checks = []
expected = bytearray()
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,r in enumerate(map(json.loads,f)):
        key = r['key']
        assert key==(34901+i//512)*10000+i%512
        t,b = r['gold']
        assert tuple(t) not in seen
        seen.add(tuple(t))
        gold = t+[b]
        weights = meta['fits'][i//512]['weights']
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        truth = [run(gold,w) for w in test]
        pool = np.frombuffer(bytes.fromhex(r['pool']),np.uint8).reshape(1024,12)
        q,y = np.array(r['trace']).T
        assert len(set(q))==len(q)==48
        lengths = np.array([len(bin(j))-3 for j in q+1])
        noise = random.Random(key)
        base = votes(pool[:,1:])
        order = list(range(511))
        random.Random(key+610000000).shuffle(order)
        loss = np.zeros(1024,int)
        for j,(word,label) in enumerate(r['trace']):
            text = bin(word+1)[3:].translate(str.maketrans('01','ab'))
            assert label==run(gold,text)^int(noise.random()<(.01 if len(text)<=6 else .09))
            if j==36:
                assert np.array_equal(pool[:,0],loss)
            if j>=36:
                gap = loss-loss.min()
                cols = np.flatnonzero(gap<=1)
                w = np.where(gap[cols]==0,19,1)
                margin = abs(2*(base[:,cols]@w)-w.sum())
                assert word==order[margin[order].argmin()]
            order.remove(word)
            loss += base[word]!=label
        for arm in ['D','LC','EC','LM','EM']:
            rec = r[arm]
            if arm.startswith('E'):
                raw = bytes.fromhex(rec['tables'])
                tables = np.frombuffer(raw,np.uint8).reshape(1024,11)
                v = votes(tables)
                if i%512<8:
                    checks.append(' '.join(map(str,weights[arm[1]]+sum(r['trace'][:36],[]))))
                    expected.extend(raw)
            else:
                tables,v = pool[:,1:],base
            mismatch = v[q]!=y[:,None]
            w = np.ones(48,int) if arm=='D' else np.array(weights[arm[1]])[lengths]
            prefix = mismatch[:36].sum(0)
            if arm.startswith('E'):
                inclusion = w[:36]@mismatch[:36]
                assert (np.diff(inclusion)>=0).all()
            scores = w@mismatch
            tied = np.flatnonzero(scores==scores.min())
            model = min((prefix[k],bytes(tables[k])) for k in tied)[1]
            assert model.hex()==rec['model'] and equivalent(model,gold)==rec['exact']
            assert bool((tables==gold).all(1).any())==rec['covered']
            pred = bytes(run(model,w) for w in test)
            assert pred.hex()==rec['labels'] and rec['correct']==sum(x==y for x,y in zip(pred,truth))
assert i==1535 and len(checks)==48
assert subprocess.check_output([sys.argv[2]],input='\n'.join(checks).encode())==expected
print('Verified 48 exhaustive shortlists, 1536 policies, 7680 products, 983040 labels')
