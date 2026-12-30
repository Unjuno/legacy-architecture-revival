"""Descriptive validation decisions versus downstream cohort differences."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
fits = json.loads((root/'meta.json').read_text())['fits']
results = {k:[] for k in fits[0]}
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,row in enumerate(map(json.loads,f)):
        for k,r in row.items():
            results[k].append(int(r['P']['exact'])-int(r['L']['exact']))
out = {}
for k,d in results.items():
    diff = np.array(d).reshape(48,16).sum(1)
    active = np.array([x[k]['use'] for x in fits])
    out[k] = {}
    for name,selected in [('on',active),('off',~active)]:
        v = diff[selected]
        out[k][name] = dict(better=int(sum(v>0)),worse=int(sum(v<0)),
                            tied=int(sum(v==0)),net_if_split=int(v.sum()))
print(json.dumps(out,indent=2))
