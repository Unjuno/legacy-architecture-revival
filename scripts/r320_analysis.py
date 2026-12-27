"""Paired task intervals and conditional delay crossover versus W."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1152
setup = json.loads((root/'meta.json').read_text())['setup']
out = dict(tied=sum(r['ties']>1 for r in rows))
times,exact,queries = {},{},{}
for a in 'NWTR':
    arms = [r['arms'][a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in arms])
    total = []
    for r,s in zip(rows,arms):
        total.append((setup/384+r['observe']+r['scan']+r['W' if a=='W' else 'N']['ns']
                      +s['resolve']+s['execute'])/1e6)
    times[a] = np.array(total)
    queries[a] = np.array([48+bool(s['extra']) for s in arms])
    diff = exact[a]-exact['N']
    out[a] = dict(exact=int(exact[a].sum()),accuracy=np.mean([s['correct']/128 for s in arms]),
                  gained=int(sum(diff>0)),lost=int(sum(diff<0)),mean_ms=times[a].mean(),
                  min_median_max_ms=np.quantile(total,[0,.5,1]).tolist(),answers=queries[a].mean(),
                  delayed_ms=np.mean(times[a]+queries[a]))
gain,gap,ratio = [],[],[]
for j in range(3):
    ix = j*384+np.random.default_rng(32001+j+320).integers(384,size=(10000,384))
    def ci(x):
        return np.quantile(x,[.005,.995]).tolist()
    gain.append(ci((exact['T']-exact['R'])[ix].mean(1)))
    gap.append(ci((exact['T']-exact['W'])[ix].mean(1)))
    ratio.append(ci((times['T']+queries['T'])[ix].mean(1)/(times['W']+queries['W'])[ix].mean(1)))
h6 = h9 = 'UNCERTAIN'
if all(lo!=hi for lo,hi in gain):
    if all(lo>.01 for lo,hi in gain):
        h6 = 'PASS'
    elif all(hi<.01 for lo,hi in gain):
        h6 = 'FAIL'
if all(lo!=hi for lo,hi in gap+ratio):
    if all(lo>-.01 for lo,hi in gap) and all(hi<1 for lo,hi in ratio):
        h9 = 'PASS'
    elif all(hi<-.01 for lo,hi in gap) or all(lo>1 for lo,hi in ratio):
        h9 = 'FAIL'
out['H06'] = dict(decision=h6,gain=gain)
out['H09'] = dict(decision=h9,gap=gap,ratio=ratio)
saving = (times['W']-times['T']).mean()
if (exact['T']-exact['W']).mean()>=-.01 and saving>0 and out['tied']:
    out['break_even_ms'] = saving/(out['tied']/len(rows))
print(json.dumps(out,indent=2))
