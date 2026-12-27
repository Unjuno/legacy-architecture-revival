"""Post hoc localization of misses after late widening."""
from collections import Counter
import json
from pathlib import Path
import sys

counts = Counter()
with open('results/r334/tasks.jsonl') as src,(Path(sys.argv[1])/'tasks.jsonl').open() as f:
    for r,row in zip(map(json.loads,src),map(json.loads,f),strict=True):
        assert r['key']==row['key']
        edges,mask = r['gold']
        target = bytes(edges+[mask])
        data = bytes.fromhex(row['pool'])
        index = next((j//12 for j in range(0,len(data),12) if data[j+1:j+12]==target),1024)
        stage = 'outside' if index==1024 else 'narrow' if index<row['n'] else 'added'
        assert (stage=='narrow')==r['N']['covered']
        counts[stage] += 1
        counts[stage+'_exact'] += row['T']['exact']
        counts[stage+'_expanded'] += row['expand']
print(json.dumps(counts,indent=2))
