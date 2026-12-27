"""Explore uncertainty in reuse savings, conditioning on observed quality."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'inputs.jsonl').open()))
runs = [list(map(json.loads,(root/f'run{j}.jsonl').open())) for j in range(2)]
assert all([r['key'] for r in run]==[r['key'] for r in rows] for run in runs)
times = np.array([[np.mean([ns for run in runs for arm,ns in run[i]['samples'] if arm==k])/16
                   for k in 'gjw'] for i in range(768)])
cost = np.array([r['w_ns'] for r in rows])
majority = np.array([len(r['model']['j'])==26 for r in rows])
assert all(r['model']['j'][4:]==r['model']['w'] for r,m in zip(rows,majority) if m)
rng = np.random.default_rng(25001)
saving = np.zeros(10000)
compile_ns = np.zeros(10000)
for start in range(0,768,256):
    ix = rng.integers(start,start+256,size=(10000,256))
    samples = times[ix].sum(1)
    saving += (samples[:,:2].min(1)-samples[:,2])/768
    compile_ns += cost[ix].sum(1)/768
report = dict(majority=int(majority.sum()),saving_ns=np.quantile(saving,[.025,.975]).tolist(),
              nonpositive_draws=int((saving<=0).sum()),net_ms={})
for n in (100,10000,1000000):
    report['net_ms'][n] = np.quantile((saving*n-compile_ns)/1e6,[.025,.975]).tolist()
with (root/'sensitivity.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report)
