"""Post hoc attainable counts under fixed banks and mask fitting."""
import json
from pathlib import Path
import sys
from itertools import product
from test_r310 import fit

words = [w for n in range(9) for w in product((0,1),repeat=n)]
root = Path(sys.argv[1])
out = dict(any_mask=0,majority=0,majority_minimum_loss=0,indexed=0,indexed_missing=0)
with open('results/r327_retry/tasks.jsonl') as f,(root/'tasks.jsonl').open() as g:
    subset = (r for i,r in enumerate(map(json.loads,f)) if i%448>=256)
    for r,row in zip(subset,map(json.loads,g),strict=True):
        t,b = r['gold']
        out['indexed'] += r['C']['exact']
        bank = bytes.fromhex(row['bank'])
        if bytes(t) not in {bank[i:i+10] for i in range(0,len(bank),10)}:
            out['indexed_missing'] += r['C']['exact']
            continue
        out['any_mask'] += 1
        examples = [(words[q],y) for q,y in r['trace']]
        loss,mask = fit(t,examples)
        if mask==b:
            out['majority'] += 1
            out['majority_minimum_loss'] += loss==fit(bank[:10],examples)[0]
print(json.dumps(out,indent=2))
