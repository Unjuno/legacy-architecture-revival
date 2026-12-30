"""Paired ratios of total means. All timings in the report are milliseconds."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1536
setup = json.loads((root/'meta.json').read_text())['setup']/512e6
times,report = {},dict(setup_ms=setup)
for arm in ['NA','NB','PA','PB']:
    fields = ['observe','scan','active','execute']
    matrix = np.array([[r[arm][k] for k in fields] for r in rows])/1e6
    assert (matrix>0).all()
    t = times[arm] = setup+matrix.sum(1)
    report[arm] = dict(mean=t.mean(),components=dict(zip(fields,matrix.mean(0))),
                       blocks=t.reshape(3,-1).mean(1).tolist(),
                       min_median_max=np.quantile(t,[0,.5,1]).tolist())

rng = np.random.default_rng(325)
pairs = [('NA','NB',1),('NA','PA',.90),('NB','PB',.90)]
samples = []
for _ in range(100):
    idx = (rng.integers(512,size=(100,3,512))+512*np.arange(3)[None,:,None]).reshape(100,-1)
    means = {a:t[idx].mean(1) for a,t in times.items()}
    samples.extend(zip(*(means[a]/means[b] for a,b,_ in pairs)))
for (a,b,limit),(lo,hi) in zip(pairs,np.quantile(samples,[.005,.995],axis=0).T):
    decision = 'UNCERTAIN'
    if lo<hi:
        if hi<=limit:
            decision = 'PASS'
        elif lo>limit:
            decision = 'FAIL'
    report[a+'/'+b] = dict(ratio=times[a].mean()/times[b].mean(),
                            interval=[lo,hi],decision=decision)
print(json.dumps(report,indent=2))
