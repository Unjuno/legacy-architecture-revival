"""Locate failures under the common 1024-candidate restriction."""
from collections import Counter
import json
from pathlib import Path
import sys
from test_r310 import run
from itertools import product

words = [''.join(w) for n in range(9) for w in product('ab',repeat=n)]
counts = Counter()
with (Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for r in map(json.loads,f):
        edges,mask = r['gold']
        gold = bytes(edges+[mask])
        pool = bytes.fromhex(r['pool'])
        k = next((i//12 for i in range(0,len(pool),12) if pool[i+1:i+12]==gold),1024)
        rec = r['D']
        if rec['exact']:
            counts['exact'] += 1
        elif k==1024:
            counts['outside'] += 1
        else:
            def loss(model):
                return sum(run(model,words[q])!=y for q,y in rec['trace'])
            gap = loss(gold)-loss(bytes.fromhex(rec['model']))
            assert gap>=0
            counts['tie' if gap==0 else 'strict'] += 1
print(json.dumps(counts,indent=2))
