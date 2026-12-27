"""Post hoc loss attribution, checking canonical training graph separation."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
with np.load('results/r181/train.npz') as f:
    train = set(map(tuple,f['y'][:,:50].reshape(-1,10,5).argmax(2)))
with gzip.open('results/r343/tasks.jsonl.gz','rt') as f:
    test = set(tuple(r['gold'][0]) for r in map(json.loads,f))
assert len(test)==3072 and not train.intersection(test)
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
ranks = list(map(json.loads,(root/'ranks.jsonl').read_text().splitlines()))
assert [r['key'] for r in rows]==[s['key'] for s in ranks]
out = dict(train_graphs=len(train),test_graphs=len(test),overlap=0)
for name,subset in [('primary',[r['primary'] for r in rows]),('absent',[not r['present'] for r in rows])]:
    pairs = [(r,s) for r,s,keep in zip(rows,ranks,subset) if keep]
    assert all(s['best']<=s['target_loss'] for r,s in pairs)
    out[name] = dict(n=len(pairs),tied_best=sum(s['best']==s['target_loss'] and s['ties']>1 for r,s in pairs),
                     strictly_beaten=sum(s['best']<s['target_loss'] for r,s in pairs),
                     unique_best=sum(s['best']==s['target_loss'] and s['ties']==1 for r,s in pairs),
                     rank_median=float(np.median([s['rank'] for r,s in pairs])),
                     switched=sum(r['B']['model']!=r['R']['model'] for r,s in pairs))
print(json.dumps(out,indent=2))
