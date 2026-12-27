"""Post hoc decomposition by the only checkpoint, with no timing extrapolation."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1])
changes = json.loads((root/'summary.json').read_text())['2']['changes_pp']
groups = {}
with (root/'runs.jsonl').open() as src:
    for r in map(json.loads,src):
        a,b = r['arms']['0'],r['arms']['2']
        if b['exit_at'] is None:
            continue
        (_,first,second,cutoff), = b['checks']
        gap = min(second,cutoff)-first
        g = groups.setdefault(gap,dict(n=0,changed=0,saved=0))
        g['n'] += 1
        g['changed'] += str(r['key']) in changes
        g['saved'] += len(a['trace'])-44
print(json.dumps(groups,indent=2,sort_keys=True))
