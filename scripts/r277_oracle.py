"""Exploratory exact conditional ceiling for selection on recorded shortlists."""
import json
from pathlib import Path
import sys
from r251_exact import count

rows = []
with (Path(sys.argv[1])/'runs.jsonl').open() as src:
    for r in map(json.loads,src):
        e = r['evidence']
        gold = bytes([*r['gold'][0],r['gold'][1]])
        pool = bytes.fromhex(e['final'])
        loss = e['loss']
        hits = [count(pool[12*i+1:12*i+12],gold,70) for i in range(16)]
        first = hits[loss.index(min(loss))]
        tied = max(h for h,c in zip(hits,loss) if c==min(loss))
        assert first<=tied<=max(hits)
        rows.append((tied-first,max(hits)-first))
assert len(rows)==1536
for name,gains in zip(('ties','full'),zip(*rows)):
    print(name,sum(x>0 for x in gains),sum(gains)*100/(len(rows)*2**70),'pp')
