"""Descriptive exit-stage decomposition of accuracy changes."""
import json
import sys
from pathlib import Path
from r251_exact import count

groups = {k:[] for k in (40,44,48)}
with (Path(sys.argv[1])/'runs.jsonl').open() as src:
    for r in map(json.loads,src):
        a,b = [r['arms'][i] for i in ('0','2')]
        if b['exit_at'] is None:
            continue
        gold = bytes([*r['gold'][0],r['gold'][1]])
        delta = count(bytes.fromhex(b['table']),gold,70)-count(bytes.fromhex(a['table']),gold,70)
        groups[b['exit_at']].append((r['key'],delta))
for stage,rows in groups.items():
    print(stage,len(rows),sum(d>0 for _,d in rows),sum(d<0 for _,d in rows),
          sum(d for _,d in rows)*100/1536/2**70,[k for k,d in rows if d])
