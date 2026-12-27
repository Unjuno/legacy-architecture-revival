"""Post hoc test-label oracle. Never used for selection or evaluation gates."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r295 import words

counts = {p:[] for p in 'EL'}
with open('results/r294/tasks.jsonl') as a,open('results/r295/tasks.jsonl') as b:
    for src,row in zip(map(json.loads,a),map(json.loads,b),strict=True):
        assert src['key']==row['key']
        t,mask = src['gold']
        test = np.array([[int(ch=='b') for ch in x] for x in words(row['key'],900000000)])
        truth = np.frombuffer(bytes.fromhex(row['truth']),np.uint8)
        for p in counts:
            body = np.frombuffer(bytes.fromhex(row[p]['ties']),np.uint8).reshape(-1,11)
            state = np.zeros((len(body),128),np.uint8)
            idx = np.arange(len(body))[:,None]
            for bit in test.T:
                state = body[idx,2*state+bit]
            labels = (body[:,10,None]>>state)&1
            best = int((labels==truth).sum(1).max())
            exact = int((body==t+[mask]).all(1).any())
            assert not exact or best==128
            counts[p].append([row['key'],exact,best])
print(json.dumps(counts))
