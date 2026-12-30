"""Recompute risk matrix from packed decisions and verify assignment by enumeration."""
import gzip
from itertools import permutations
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
s = json.loads((root/'summary.json').read_text())
raw = gzip.open(root/'out.gz','rb').read()
rows = [raw[i*48*1024:(i*48+1)*1024] for i in range(48)]
cost = [[-10000]*10 for _ in range(10)]
for i in range(10):
    for j in range(i):
        a = [(r[(1<<i)+(1<<j)]) for r in rows]
        assert 1 not in a
        cost[i][j] = cost[j][i] = sum(int(x!=0) for x in a)
assert cost==s['pair_costs']
assert max(sum(row[j] for row,j in zip(cost,p)) for p in permutations(range(10)))==s['value']
print('All assignments checked',s['value'])
