"""Independent breadth-first vote table and stable rescoring audit."""
import json
from pathlib import Path
import random
import sys
import numpy as np
from test_r310 import run,equivalent

root = Path(sys.argv[1])
with open('results/r334/tasks.jsonl') as f,(root/'tasks.jsonl').open() as g:
    for i,(r,row) in enumerate(zip(map(json.loads,f),map(json.loads,g),strict=True)):
        key = r['key']
        assert key==row['key'] and row['trace']==r['N']['trace']
        if i%32==0:
            flags = []
            first = key
        flags.append((row['expand'],row['picked']))
        if i%32==31:
            k = sum(a for a,b in flags)
            assert {j for j,(a,b) in enumerate(flags) if b}==set(
                random.Random(first+335000000).sample(range(32),k))
        pool = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(1024,12)
        idx = np.arange(len(pool))
        state = np.zeros((511,len(pool)),np.uint8)
        for depth in range(8):
            lo = 2**depth-1
            hi = 2*lo+1
            for bit in range(2):
                state[hi+bit:2*hi+1:2] = pool[idx,1+2*state[lo:hi]+bit]
        q,y = np.array(row['trace']).T
        errors = ((pool[:,11]>>state[q])&1)!=y[:,None]
        initial = errors[:36].sum(0)
        assert np.array_equal(initial,pool[:,0]) and (np.diff(initial)>=0).all()
        n = row['n']
        assert pool[:n].tobytes().hex()==r['bank']
        assert n==sum(initial<=initial.min()+1)
        loss = errors.sum(0)
        narrow = loss[:n].argmin()
        wide = loss.argmin()
        assert row['loss']==loss[narrow]
        assert row['expand']==bool(np.any(initial[n:]<loss[narrow]))
        assert row['N']['model']==r['N']['model']
        rng = random.Random(key+900000000)
        test = [''.join(rng.choices('ab',k=70)) for _ in range(128)]
        t,b = r['gold']
        gold = t+[b]
        truth = [run(gold,w) for w in test]
        for a,k in [('N',narrow),('T',wide),('W',wide),('R',wide if row['picked'] else narrow)]:
            model = bytes(pool[k,1:])
            rec = row[a]
            assert rec['model']==model.hex() and rec['exact']==equivalent(model,gold)
            labels = bytes(run(model,w) for w in test)
            assert rec['labels']==labels.hex()
            assert rec['correct']==sum(x==y for x,y in zip(labels,truth))
assert i==1535
print('Checked 1572864 candidate scores, 48 allocations, 6144 products and 786432 predictions')
