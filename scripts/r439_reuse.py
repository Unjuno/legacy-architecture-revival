"""Post hoc reuse scenario, holding measured session and expected work fixed."""
import json
import sys
from pathlib import Path

rows = []
for block in json.loads(Path(sys.argv[1]).read_text())['blocks']:
    arms = block['arms']
    best = min(arms[a]['avoidable_ns'] for a in 'AL')
    for a in 'TB':
        m = arms[a]
        running = m['avoidable_ns']-m['training_ns']
        saving = {k:1-(running+m['training_ns']/k)/best for k in (1,2,10)}
        rows.append(dict(seed=block['seed'],n=block['n'],arm=a,savings=saving,
                         limit=1-running/best))
print(json.dumps(rows,indent=2))
