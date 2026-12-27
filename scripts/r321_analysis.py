"""Task-paired comparisons conditional on setup and block."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
setup = json.loads((root/'meta.json').read_text())['setup']
assert len(rows)==1152
out = dict(tied47=sum(r['ties']>1 for r in rows))
exact = {}
for a in 'NFRT':
    arms = [r['arms'][a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in arms])
    delta = exact[a]-exact['N']
    total = [(setup/384+r['observe']+r['scan']+r['prefix']+s['finish']+s['execute'])/1e6
             for r,s in zip(rows,arms)]
    out[a] = dict(exact=int(exact[a].sum()),accuracy=np.mean([s['correct']/128 for s in arms]),
                  gained=int(sum(delta>0)),lost=int(sum(delta<0)),mean_ms=np.mean(total),
                  min_median_max_ms=np.quantile(total,[0,.5,1]).tolist(),
                  changed_question=sum(s['extra'][0]!=r['arms']['N']['extra'][0] for r,s in zip(rows,arms)))
extra = np.array([len(r['arms']['T']['extra'])-1 for r in rows])
out['extra_answers'] = int(extra.sum())
gain,gap,count = [],[],[]
for j in range(3):
    idx = 384*j+np.random.default_rng(32101+j+321).integers(384,size=(10000,384))
    for values,store in [(exact['F']-exact['N'],gain),(exact['F']-exact['T'],gap),(extra,count)]:
        store.append(np.quantile(values[idx].mean(1),[.005,.995]).tolist())
h6 = h9 = 'UNCERTAIN'
if all(lo!=hi for lo,hi in gain):
    if all(lo>.01 for lo,hi in gain):
        h6 = 'PASS'
    elif all(hi<.01 for lo,hi in gain):
        h6 = 'FAIL'
if all(lo!=hi for lo,hi in gap+count):
    if all(lo>-.01 for lo,hi in gap) and all(lo>0 for lo,hi in count):
        h9 = 'PASS'
    elif all(hi<-.01 for lo,hi in gap) or all(hi<=0 for lo,hi in count):
        h9 = 'FAIL'
out['H06'] = dict(gain=gain,decision=h6)
out['H09'] = dict(gap=gap,answers=count,decision=h9)
print(json.dumps(out,indent=2))
