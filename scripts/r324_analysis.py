"""Paired stratified bootstrap with fixed block counts."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1536
setup = json.loads((root/'meta.json').read_text())['setup']
out,exact,times = {},{},{}
for a in 'ARB':
    arms = [r[a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in arms])
    times[a] = np.array([(setup/512+sum(s[k] for k in ('observe','scan','active','execute')))/1e6
                         for s in arms])
    delta = exact['A']-exact[a]
    out[a] = dict(exact=int(exact[a].sum()),blocks=exact[a].reshape(3,-1).sum(1).tolist(),
                  covered=sum(s['covered'] for s in arms),
                  accuracy=np.mean([s['correct']/128 for s in arms]),
                  A_gained=int(sum(delta>0)),A_lost=int(sum(delta<0)),
                  mean_ms=times[a].mean(),min_median_max_ms=np.quantile(times[a],[0,.5,1]).tolist())
    for k in ('observe','scan','active','execute'):
        out[a][k+'_ms'] = np.mean([s[k] for s in arms])/1e6

rng = np.random.default_rng(324)
samples = []
for _ in range(100):
    idx = (rng.integers(512,size=(100,3,512))+512*np.arange(3)[None,:,None]).reshape(100,-1)
    samples.extend(zip(*[(exact['A']-exact[a])[idx].mean(1) for a in 'RB'],
                       times['A'][idx].mean(1)/times['B'][idx].mean(1)))
x,y,z = np.quantile(samples,[.005,.995],axis=0).T.tolist()
h6 = h9 = 'UNCERTAIN'
if x[0]!=x[1]:
    if x[0]>.01:
        h6 = 'PASS'
    elif x[1]<.01:
        h6 = 'FAIL'
if y[0]!=y[1] and z[0]!=z[1]:
    if y[0]>-.01 and z[1]<1:
        h9 = 'PASS'
    elif y[1]<-.01 or z[0]>1:
        h9 = 'FAIL'
out.update(H06=h6,H09=h9,A_minus_R=x,A_minus_B=y,A_over_B_ms=z)
print(json.dumps(out,indent=2))
