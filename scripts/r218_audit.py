"""Scalar allocation audit and descriptive all-task potential outcomes."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'scores.jsonl').open()))
for plan in json.loads((root/'plans.json').read_text()):
    block = [s for s in rows if s['key']//1000==plan['seed']]
    pairs = [s for s in block if s['ties']==2]
    large = sorted((s for s in block if s['ties']>2),key=lambda s:s['ties'])
    half = min(len(pairs),len(large))//2
    tasks = {'pairs':pairs[:2*half],'broad':large[:2*half],
             'fixed':large[:half],'adaptive':large[:half]}
    assert plan['keys']==[s['key'] for s in tasks[plan['arm']]]
diagnostic = {}
for lo,hi in [(3,3),(4,4),(5,1024)]:
    group = [s for s in rows if lo<=s['ties']<=hi]
    diagnostic[str(lo)] = dict(n=len(group),**{k:sum(s[k] for s in group)
        for k in ('changed_query','changed_output','adaptive','fixed')})
with (root/'strata.json').open('x') as out:
    json.dump(diagnostic,out,indent=2)
