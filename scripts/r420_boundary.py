"""Post hoc persistent lead and uniform wall-time price of probe equivalents."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
fits = json.loads((root/'summary.json').read_text())['fits']
with gzip.open(root/'runs.jsonl.gz') as f:
    trials = list(map(json.loads,f))
result = []
for fit in fits:
    costs = {}
    for s,k,r,a,n,x,y,z in trials:
        if k==fit['fit'] and a.isupper():
            costs.setdefault(n,{}).setdefault(a,[]).append(x+y+z+(fit['training_ns'] if a=='T' else 0))
    gaps = {}
    for n,arms in costs.items():
        med = {a:sorted(times)[1] for a,times in arms.items()}
        gaps[n] = min(med[a] for a in 'DEL')-med['T']
    last = max(n for n in gaps if gaps[n]<=0)
    import random
    ids = list(range(35700))
    random.Random(fit['fit']+90).shuffle(ids)
    with np.load(root/f"{fit['fit']}-values.npz") as src:
        dp,tree = src['costs'][ids[:30000]].T
    result.append(dict(fit=fit['fit'],last_nonwin=last,gap_ns=gaps[30000],
                       extra_units=float(sum(tree-dp)),ns_per_unit=gaps[30000]/sum(tree-dp)))
with (root/'boundary.json').open('x') as dst:
    print(json.dumps(result,indent=2),file=dst)
