"""Secondary matched comparisons, outside the registered H2 decisions."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'inputs.jsonl').open()))
results = {}
for arm,control in [('J','j'),('c','d'),('c','j')]:
    def correct(r,k):
        return sum(x==y for x,y in zip(bytes.fromhex(r['truth']),bytes.fromhex(r['labels'][k])))
    diff = np.array([correct(r,arm)-correct(r,control) for r in rows])
    results[arm+'-'+control] = dict(words=int(diff.sum()),better=int((diff>0).sum()),
                                    worse=int((diff<0).sum()),same=int((diff==0).sum()))
summary = json.loads((root/'summary.json').read_text())
for k in ('wide','narrow'):
    saving = (summary[k]['speed']-1)*summary['mean_us']['c']
    results[k] = dict(saving_us=saving)
    if k=='wide' and saving>0:
        results[k]['compile_recovery_batches'] = 1000*summary['build_ms']['compile_ns']/saving
with (root/'diagnostics.json').open('x') as f:
    json.dump(results,f,indent=2)
