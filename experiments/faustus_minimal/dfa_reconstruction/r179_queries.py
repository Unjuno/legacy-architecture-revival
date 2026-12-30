"""Compare four active query schedules, sharing the initial ranking."""
import random, json, sys
from pathlib import Path
import numpy as np
from active_policy import policy, m

root = Path(sys.argv[1])
lines = {n:(root/f'search{n}.txt').read_text().splitlines()[1:] for n in (40,48)}
with (root/'decisions.jsonl').open('x') as fh:
    for i,r in enumerate(map(json.loads,(root/'tasks.jsonl').open())):
        lists = {n:np.fromstring(v[i],sep=' ',dtype=int)[1:].reshape(256,12)
                 for n,v in lines.items()}
        order = [(n,w) for n in lists for w in (64,256)]
        random.Random(r['key']+2000000).shuffle(order)
        result = {}
        for n,w in order:
            def answer(q,j):
                return m.accepts(*r['gold'],m.WORDS[q])^r['noise'][n+j]
            arm = ('E' if n==40 else 'L')+str(w)
            result[arm] = policy(lists[n][:w],'active',None,answer,56-n)
        print(json.dumps(result),file=fh)
