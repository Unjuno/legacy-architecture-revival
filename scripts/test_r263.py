"""Exhaustive small-loss boundary checks independent of the benchmark."""
import itertools
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r263 import certificate

for outside in range(7):
    for raw in itertools.product(range(7),repeat=3):
        best = min(raw)
        rivals = list(raw)
        rivals.remove(best)
        rivals.append(outside)
        for remaining in range(1,5):
            expected = all(best+remaining < x for x in rivals)
            for bounds in [(outside,8),(8,outside)]:
                assert certificate(*bounds)(np.array(raw,np.uint8),remaining)==expected
print('all 19208 bound checks passed')

import json
from r254 import ask

with open('results/r262/runs.jsonl') as src:
    n = 0
    for r in map(json.loads,src):
        row = r['full']
        pool = np.frombuffer(bytes.fromhex(row['pool']),np.uint8).reshape(256,12)
        last = row['trace'][48:]
        assert ask(pool,lambda q,j:last[j][1])==last
        n += 1
assert n==768
print('all 768 archived R262 final question traces reproduced')
