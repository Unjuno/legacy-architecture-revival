import itertools as it
import json
from pathlib import Path

orders = list(it.product(it.permutations(range(3)),it.product((-1,1),repeat=3)))
patterns = list(it.product((-1,0,1),repeat=3))[:13]
for x in patterns:
    print(*[int(next(x[k]*s for k,s in zip(p,d) if x[k])>0) for p,d in orders])
tree = json.loads(Path('results/r481/policy.json').read_text())['queries']
print(*(patterns.index(tuple(tree[bin(i)[3:]])) for i in range(1,512)))
p = json.loads(Path('results/r486/summary.json').read_text())['permutation']
weights = [290 if not m else int(m.bit_count()<=2) for m in range(1024)]
for i,j in enumerate(p):
    weights[((1<<i)|(1<<j))%1024] += 5
assert sum(weights)==400
print(*weights)
