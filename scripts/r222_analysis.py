"""Bootstrap paired task medians and account for one-time layout preparation."""
import json
import math
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
runs = list(map(json.loads,(root/'paired.jsonl').open()))
assert len(runs)==384 and all(len(r['rounds'])==3 for r in runs)
ns = np.array([[[t[a] for a in 'BT'] for t in r['rounds']] for r in runs])
times = np.median(ns,axis=1)
blocks = []
for i in range(3):
    seed = 22201+i
    sl = slice(i*128,i*128+128)
    assert [r['key'] for r in runs[sl]]==list(range(seed*1000,seed*1000+128))
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    b,t = times[sl][ix].sum(1).T
    total = times[sl].sum(0)
    blocks.append(dict(seed=seed,speed=total[0]/total[1],
                       ci=np.quantile(b/t,[.025,.975]).tolist(),total_ns=total.tolist()))
decision = ('PASS' if all(2<=r['ci'][0]<r['ci'][1] for r in blocks) else
            'FAIL' if all(r['ci'][1]<2 for r in blocks) else 'UNCERTAIN')
summary = dict(decision=decision,blocks=blocks)
for i,(name,a) in enumerate(zip(('baseline','transpose'),'BT')):
    meta = json.loads((root/(name+'.json')).read_text())
    solo = list(map(json.loads,(root/(name+'.jsonl')).open()))
    assert [s['key'] for s in solo]==[r['key'] for r in runs]
    summary[a] = dict(meta,total_ns=times[:,i].sum(),median_ns=np.median(times[:,i]),
                      span_ns=[times[:,i].min(),times[:,i].max()],
                      isolated_ns=sum(s['rounds'][0][a] for s in solo))
saving = (times[:,0]-times[:,1]).mean()
extra = summary['T']['T_ns']-summary['B']['B_ns']
summary['reuse_tasks'] = max(1,math.ceil(extra/saving)) if saving>0 else None
with (root/'summary.json').open('x') as out:
    json.dump(summary,out,indent=2)
print(summary)
