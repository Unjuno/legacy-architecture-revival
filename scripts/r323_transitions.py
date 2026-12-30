"""Descriptive decomposition of changes versus 40 on identical targets."""
from collections import Counter
import json
from pathlib import Path
import sys

def stage(r):
    if not r['shortlisted']:
        return 'outside_1024'
    if not r['covered']:
        return 'outside_tier'
    return 'exact' if r['exact'] else 'selection'

out = {n:Counter() for n in ('36','32')}
with (Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for row in map(json.loads,f):
        for n in out:
            out[n][stage(row['40'])+' to '+stage(row[n])] += 1
assert all(sum(c.values())==3072 for c in out.values())
print(json.dumps(out,indent=2))
