"""Descriptive error transitions and timing for audited R183 records."""
import json, sys
from collections import Counter
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
scores = list(map(json.loads,(root/'scores.jsonl').open()))
logs = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(scores)==len(logs)==384
out = {}
for arm in 'BSEJGW':
    values = [r[arm] for r in scores]
    result = out[arm] = dict(included=sum(v['included'] for v in values),
        exact=sum(v['exact'] for v in values),accuracy=np.mean([v['accuracy'] for v in values]))
    if arm!='W':
        times = np.array([r[arm]['total_ns'] for r in logs])/1e6
        result.update(drop=Counter(v['drop'] for v in values),mean_ms=times.mean(),
                      range_ms=np.quantile(times,[0,.5,1]).tolist(),
                      mean_expansions=np.mean([sum(r[arm]['counts']) for r in logs]))
    else:
        result['wall_ms_per_task'] = json.load(open(root/'wide.json'))['meta']['total_ns']/384e6

for a,b in ['BS','BE','BJ','SJ','SG','JW']:
    diff = [r[b]['exact']-r[a]['exact'] for r in scores]
    out[a+' to '+b] = dict(wins=diff.count(1),losses=diff.count(-1),unchanged=diff.count(0))
for arm in 'SJ':
    cases = [r[arm] for r in scores if r['B']['drop']==7]
    out['B lost at seven to '+arm] = dict(drop=Counter(v['drop'] for v in cases),
        included=sum(v['included'] for v in cases),exact=sum(v['exact'] for v in cases))
print(json.dumps(out,indent=2))
