"""Crosswalk the R187 historical topology screen with later acquisition."""
from pathlib import Path
import json
import sys
import numpy as np


def records(path):
    with open(path) as src:
        yield from map(json.loads,src)


def topology(row):
    return tuple(row['gold'][0])


prior = {176:{topology(r) for p in Path('results/r176').glob('1760?.jsonl')
              for r in records(p) if r['target'] is None}}
for c in (178,179,180,183):
    prior[c] = {topology(r) for r in records(f'results/r{c}/tasks.jsonl')}
with np.load('results/r181/train.npz') as train:
    prior[181] = set(map(tuple,train['y'][:,:50].reshape(-1,10,5).argmax(2)))
for c in (273,276,277,278,279,280,281,282):
    prior[c] = set(map(topology,records(f'results/r{c}/runs.jsonl')))
rows = list(records(Path(sys.argv[1])/'runs.jsonl'))
assert len(rows)==len(set(map(topology,rows)))==768
out = {c:[r['key'] for r in rows if topology(r) in ts] for c,ts in prior.items()}
if rows[0]['key']==282010000:
    del out[282]
else:
    assert rows[0]['key']==283010000 and not any(out.values())
print(json.dumps(out,indent=2))
