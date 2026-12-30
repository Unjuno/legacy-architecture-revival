"""Descriptive comparison across two test streams sharing the same fits."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
seen = set()
result = {}
for path in (Path('results/r212'),root):
    rows = list(map(json.loads,(path/'scores.jsonl').open()))
    tasks = list(map(json.loads,(path/'tasks.jsonl').open()))
    assert len(rows)==len(tasks)==384
    for s,t in zip(rows,tasks):
        topology = tuple(t['gold'][0])
        assert s['key']==t['key'] and topology not in seen
        seen.add(topology)
    contrasts = {}
    for a in ('catalogue','consensus','zero'):
        delta = [s['assisted']['exact']-s[a]['exact'] for s in rows]
        contrasts[a] = dict(gains=delta.count(1),losses=delta.count(-1),net=sum(delta))
    result[str(rows[0]['key']//100000)] = contrasts
with (root/'replication.json').open('x') as out:
    json.dump(result,out,indent=2)
print(result)
