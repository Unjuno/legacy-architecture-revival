"""Scalar signed lexicographic replay with independent integer bit sets."""
import json
import sys
from math import comb
from pathlib import Path

w = [[comb(i,k-1) for k in (2,6,16,64)] for i in range(256)]
rows = Path('results/r507/runs.jsonl').read_text().splitlines()
observed = (Path(sys.argv[1])/'counts.jsonl').read_text().splitlines()
assert len(rows)==512
for line,result in zip(rows,observed,strict=True):
    r = json.loads(line)
    t = r['task']
    def order(p):
        return sorted(range(256),key=lambda v:tuple((v>>i&1)*t['d'][i] for i in p))
    lower = [0]*256
    mask = 0
    for v in order(t['order']):
        lower[v] = mask
        mask |= 1<<v
    for blob,counts in zip(r['payloads'],zip(*json.loads(result)),strict=True):
        mask = 0
        totals = [0]*4
        for v in order([x//2 for x in bytes.fromhex(blob)]):
            for j,n in enumerate(w[(lower[v]&mask).bit_count()]):
                totals[j] += n
            mask |= 1<<v
        assert tuple(totals)==counts
print('PASS',len(rows)*15*4)
