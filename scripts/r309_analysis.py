"""Conditional task bootstrap and observed first-edit rankings."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
scores = {}
out = {}
for a in 'GB':
    group = [r[a] for r in rows]
    distances = [g['distance'][0] for g in group]
    ranks = []
    productive = []
    for g in group:
        d = g['distance']
        order = sorted(range(1,41),key=g['first'].__getitem__)
        ranks.append(next((k for k,j in enumerate(order,1) if d[j]<d[0]),41))
        productive.append(d[g['path'][0]['move']]<d[0])
    out[a] = dict(distance_histogram=dict(Counter(distances)),mean_distance=np.mean(distances),
                  mean_canonical=np.mean([g['canonical'] for g in group]),
                  productive_first=sum(productive),median_first_productive_rank=np.median(ranks),
                  top_four=sum(k<=4 for k in ranks),
                  strict_first=sum(g['path'][0]['move']!=0 for g in group),
                  fewer_moves_than_distance=sum(sum(s['move']!=0 for s in g['path'])<d
                                               for g,d in zip(group,distances)))
    for phase in ['before','after']:
        scores[a+phase] = np.array([g[phase]['correct'] for g in group])/128
        out[a][phase] = dict(accuracy=scores[a+phase].mean(),exact=sum(g[phase]['exact'] for g in group))
for name,base in [('H06','Gbefore'),('H10','Bafter')]:
    delta = scores['Gafter']-scores[base]
    intervals = []
    for block,group in enumerate(delta.reshape(3,128),30001):
        idx = np.random.default_rng(block+309).integers(128,size=(10000,128))
        intervals.append(np.quantile(group[idx].mean(1),[.005,.995]).tolist())
    decision = ('PASS' if all(lo>.05 for lo,hi in intervals) else
                'FAIL' if all(hi<.05 for lo,hi in intervals) else 'UNCERTAIN')
    out[name] = dict(mean=delta.mean(),ci99=intervals,decision=decision,
                     better_equal_worse=[int((delta>0).sum()),int((delta==0).sum()),int((delta<0).sum())])
print(json.dumps(out,indent=2))
