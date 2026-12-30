"""Post hoc attribution of failures on each arm's actual transcript."""
import json, sys
from collections import Counter
from pathlib import Path
from dfa_five import loss

p = Path(sys.argv[1])
tasks = list(map(json.loads,(p/'tasks.jsonl').open()))
scores = list(map(json.loads,(p/'scores.jsonl').open()))
prefix = json.load(open(p/'prefix.json'))
for arm in 'BWR':
    models = (p/f'{arm}.bin').read_bytes()
    logs = json.load(open(p/f'{arm}.json'))
    reasons = Counter()
    for i,(task,result,log) in enumerate(zip(tasks,scores,logs,strict=True)):
        if result[arm][1]:
            continue
        if not result[arm][0]:
            reasons['excluded'] += 1
            continue
        trace = task['trace']+(prefix[i]['trace'] if arm=='R' else [])+log['trace']
        t = models[11*i:11*(i+1)]
        gap = loss(task['gold'],trace)-loss((t[:10],t[10]),trace)
        assert gap>=0 and len(trace)==56
        reasons['strict' if gap else 'tie'] += 1
    print(arm,dict(reasons))
