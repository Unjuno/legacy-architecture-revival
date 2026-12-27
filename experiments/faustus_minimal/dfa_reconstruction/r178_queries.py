"""Run all late policies on the same stored candidates."""
import json, sys, time, random
from pathlib import Path
import numpy as np
import r110_family_generalization as m


from active_policy import policy

root = Path(sys.argv[1])
lines = (root/'search.txt').read_text().splitlines()
assert len(lines)==385
with (root/'decisions.jsonl').open('x') as fh:
    for r,line in zip(map(json.loads,(root/'tasks.jsonl').open()),lines[1:],strict=True):
        body = np.fromstring(line,sep=' ',dtype=int)[1:].reshape(64,12)
        def answer(q,j):
            return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][j]
        choices = dict(repeat=[q for q,y in r['trace'][:8]],uniform=r['extra'],active=None)
        arms = random.Random(r['key']+2000000).sample(list(choices),3)
        print(json.dumps({a:policy(body,a,choices[a],answer) for a in arms}),file=fh)
