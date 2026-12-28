"""Descriptive timing and external-price sensitivity. Separate from R460 gates."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
units = json.loads((root/'summary.json').read_text())['units']
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
raw = {(s,r,a):v for s,r,a,*v in rows}
assert len(raw)==144
result = []
for g in units:
    s = g['seed']
    diffs = []
    for rep in range(3):
        a,u = (raw[s,rep,k] for k in 'AU')
        # Common grid, labels, and fit cancel from the paired differences.
        diffs.append([a[5]-u[5],sum(a[7:9])-sum(u[7:9]),-u[4]])
    delta = np.sum(diffs,axis=1)
    assert np.array_equal(delta,np.subtract(g['A']['cpu'],g['U']['cpu']))
    result.append(dict(seed=s,components=diffs,median_delta=int(np.median(delta))))
assert len(result)==24
cpu = np.array([r['median_delta'] for r in result])
out = dict(units=result,mean_cpu_saving_ns=cpu.mean())
for metric in ('expected','actual'):
    work = np.array([g[metric] for g in units])
    assert np.allclose(cpu+40000*work,[g[metric+'_ns'] for g in units],rtol=0,atol=.01)
    values = {}
    for price in (0,10,20,40,80):
        saving = cpu+1000*price*work
        values[price] = dict(mean_ns=saving.mean(),wins=int((saving>0).sum()))
    out[metric] = dict(prices_us=values,work_saving=work.mean(),
                       mean_crossing_ns=-cpu.mean()/work.mean() if work.mean()>0 else None)
with (root/'sensitivity.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
