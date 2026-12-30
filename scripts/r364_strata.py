"""Post hoc retrieval timing by realized fraction of skipped blocks."""
import gzip
import json
from pathlib import Path
import sys

with gzip.open(Path(sys.argv[1])/'tasks.jsonl.gz','rt') as f:
    rows = list(map(json.loads,f))
out = []
for i in range(4):
    group = [r for r in rows if min(3,4*r['skipped']//r['blocks'])==i]
    cost = {a:sum(t['retrieve'] for r in group for t in r['times'] if t['arm']==a)/2 for a in 'BP'}
    out.append(dict(lower=i/4,n=len(group),ns=cost,ratio=cost['B']/cost['P'] if group else None))
print(json.dumps(out,indent=2))
