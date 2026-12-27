"""Post hoc tie-size diagnostic for the medoid's symmetry limitation."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
groups = {name:[] for name in ('one','two','many')}
for s,r in zip((root/'scores.jsonl').open(),(root/'runs.jsonl').open(),strict=True):
    s,r = json.loads(s),json.loads(r)
    n = s['ties']
    if n<=2:
        for a in ('consensus','short','long'):
            assert r[a]['model']==r['catalogue']['model']
    groups['one' if n==1 else 'two' if n==2 else 'many'].append(s)
out = {}
for k,rows in groups.items():
    out[k] = dict(n=len(rows),eligible=sum(r['eligible'] for r in rows),
                  exact={a:sum(r[a]['exact'] for r in rows) for a in ('consensus','long')})
with (root/'ties.json').open('x') as fh:
    json.dump(out,fh,indent=2)
print(out)
