"""Post hoc conditional expectation with path mismatch and catalogue ties."""
import json
from itertools import product
from pathlib import Path
import sys

root = Path(sys.argv[1])
tasks = {r['key']:r['gold'] for r in map(json.loads,(root/'tasks.jsonl').open())}
inputs = {r['key']:r['tables'] for r in map(json.loads,(root/'runs.jsonl').open()) if r['ties']==4}


def bit(t,q):
    state = 0
    for k in range((q+1).bit_length()-2,-1,-1):
        state = t[2*state+((q+1)>>k&1)]
    return (t[-1]>>state)&1


def score(code,tables,gold):
    a,b,c = [code>>j&511 for j in (0,9,18)]
    total = 0
    for i,j in product((0,1),repeat=2):
        y = bit(gold,a)^i
        q = c if y else b
        z = bit(gold,q)^j
        winner = min(tables,key=lambda t:(bit(t,a)!=y)+(bit(t,q)!=z))
        if winner==gold:
            total += (1 if i else 19)*(1 if j else 19)
    return total/400


records = []
for p in map(json.loads,(root/'plans.jsonl').open()):
    k = p['key']
    if k in inputs:
        t,a = tasks[k]
        records.append(dict(key=k,eligible=t+[a] in inputs[k],
                            **{m:score(code,inputs[k],t+[a]) for m,code in p['codes'].items()}))
with (root/'noise.jsonl').open('x') as out:
    for r in records:
        print(json.dumps(r),file=out)
print({m:sum(r[m] for r in records) for m in ('eligible','full','early','lookup')},
      sum(r['full']!=r['early'] for r in records))
