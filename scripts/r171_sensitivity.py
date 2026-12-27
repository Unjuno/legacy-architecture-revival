"""Post hoc task median sensitivity at the primary length."""
from pathlib import Path
import sys
import json
import numpy as np

out = {}
for seed in range(17101,17104):
    batches = [json.loads(line)['batches']['64'] for line in
               (Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()]
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    block = out[seed] = {}
    med = {}
    for k in 'DNS':
        t = np.array([[x for a,x in zip(b['order'],b['ns']) if a==k] for b in batches])
        med[k] = np.median(t,axis=1)
        block[k] = dict(mean_median_ns=med[k].mean(),maximum_ns=int(t.max()),
                        over_ms=int((t>1000000).sum()))
    for k in 'NS':
        d,x = med['D'],med[k]
        block['D/'+k] = [d.mean()/x.mean(),*np.quantile(d[ix].sum(1)/x[ix].sum(1),[.025,.975])]
print(json.dumps(out,indent=2))
