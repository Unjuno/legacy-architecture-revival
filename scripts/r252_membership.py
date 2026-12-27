"""Post hoc attribution using the original candidate bank, never post-selection."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
prior = {r['key']:bytes.fromhex(r['model']['j']) for r in map(json.loads,open('results/r250/inputs.jsonl'))}
gold = {r['key']:bytes(r['gold'][0]+[r['gold'][1]]) for r in map(json.loads,open('results/r249/tasks/runs.jsonl'))}
groups = {'included':[], 'absent':[]}
for r in rows:
    key = r['key']
    bank = prior[key]
    present = gold[key] in [bank[i:i+11] for i in range(10,len(bank),19)]
    groups['included' if present else 'absent'].append(r)
report = {}
for group,tasks in groups.items():
    report[group] = {'n':len(tasks)}
    for name in ('stop','uniform','active'):
        report[group][name] = dict(exact=sum(bytes.fromhex(r[name]['model']['w'])==gold[r['key']] for r in tasks),
                                   accuracy=sum(r[name]['hits'] for r in tasks)/(len(tasks)<<70))
with (root/'membership.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report)
