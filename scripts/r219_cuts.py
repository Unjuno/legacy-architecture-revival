"""Exhaust every separating system of unordered nonconstant binary cuts."""
from itertools import product, combinations
import json
from pathlib import Path
import sys

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r219 import joint

cuts = [(0,)+bits for bits in product((0,1),repeat=3) if any(bits)]
records = []
for mask in range(128):
    cols = [c for i,c in enumerate(cuts) if mask>>i&1]
    rows = list(zip(*cols))
    if len(set(rows))!=4:
        continue
    fixed = max(len(set(zip(a,b))) for a,b in combinations(cols,2))
    adaptive = max(len({(a[i],(b if a[i]==0 else c)[i]) for i in range(4)})
                   for a,b,c in product(cols,repeat=3))
    balanced = sum(sum(c)==2 for c in cols)
    assert fixed==joint(rows)[1]==3+int(balanced>=2)
    assert adaptive==3+int(balanced>=1)
    records.append(dict(mask=mask,balanced=balanced,fixed=fixed,adaptive=adaptive))
with (Path(sys.argv[1])/'cuts.json').open('x') as out:
    json.dump(records,out,indent=2)
print([sum(r['balanced']==i for r in records) for i in range(4)])
