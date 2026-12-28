"""Post hoc finite-grid tail diagnostics for the two-bin approximation."""
import gzip
import json
import numpy as np
from r431 import expected

grid = [(s,l,p) for s in range(1,36) for l in range(1,36)
        if s!=l for p in range(1,31)]
index = {v:i for i,v in enumerate(grid)}
keys = []
for s,l,p in grid:
    q = 9 if l<=17 else 26
    keys.append(index[s,l if s<=3 else q+int(q==s),p])
with gzip.open('results/r420/41911.bin.gz') as f:
    policies = np.frombuffer(f.read(),'u1').reshape(-1,2,158)[:,0]
with np.load('results/r420/41911-values.npz') as f:
    d = f['costs'][:,0]
gap = expected(np.array(grid),policies[keys])/d-1
print(json.dumps(dict(specs=len(grid),mean=float(gap.mean()),p99=float(np.quantile(gap,.99)),
                      worst=float(gap.max()),worst_spec=grid[gap.argmax()],
                      above_one_percent=int((gap>.01).sum())),indent=2))
