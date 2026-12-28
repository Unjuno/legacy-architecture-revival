"""Restore the common expected operating baseline for the 80 us scenario."""
from pathlib import Path
import sys
import json
import numpy as np

root = Path(sys.argv[1])
summary = json.loads((root/'summary.json').read_text())
totals = []
for i,row in enumerate(summary['rows']):
    with np.load(root/f"{row['seed']}.npz") as workload, np.load(
            f'results/r420/{41911+i}-values.npz') as values:
        baseline = float(values['costs'][workload['ids'],0].sum())*80000
    total = {a:baseline+v[-1] for a,v in row['priced_ns'].items()}
    best = min(total[a] for a in 'LF')
    totals.append(dict(seed=row['seed'],expected_ns=total,
                       hybrid_saving_fraction=1-total['P']/best))
print(json.dumps(totals,indent=2))
