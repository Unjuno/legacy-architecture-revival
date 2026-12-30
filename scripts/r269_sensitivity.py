"""Post hoc Monte Carlo stability check. Does not replace registered inference."""
import sys
import json
import numpy as np
from pathlib import Path
from test_r266 import records

root = Path(sys.argv[1])
rows = list(records(root/'runs.jsonl'))
delta = np.array([(r['direct']['hits']-r['active']['hits'])*100/2**70 for r in rows])
assert len(rows)==384
rng = np.random.default_rng(26999)
batches = []
for _ in range(20):
    ix = rng.integers(128,size=(10000,3,128))+128*np.arange(3)[None,:,None]
    batches.append(delta[ix].mean((1,2)))
limits = np.quantile(batches,.0125,axis=1)
print(json.dumps(dict(draws=200000,seed=26999,
    ci=np.quantile(batches,[.0125,.9875]).tolist(),
    ten_thousand_draw_lower_limits=limits.tolist(),
    batches_clearing_margin=int(sum(limits>=-.5))),indent=2))
