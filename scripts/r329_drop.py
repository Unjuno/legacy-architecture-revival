"""Post hoc distinction between strict losses and boundary ties."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

words = [w for n in range(9) for w in product((0,1),repeat=n)]


def error(t,examples):
    counts = [[0,0] for _ in range(5)]
    for w,y in examples:
        h = 0
        for bit in w:
            k = 2*h+bit
            if k>=len(t):
                break
            h = t[k]
        else:
            counts[h][y] += 1
    return sum(map(min,counts))


root = Path(sys.argv[1])
stats = {a:Counter() for a in 'CH'}
with open('results/r327_retry/tasks.jsonl') as f,(root/'tasks.jsonl').open() as g:
    subset = (r for i,r in enumerate(map(json.loads,f)) if i%448<128)
    for r,row in zip(subset,map(json.loads,g),strict=True):
        target = bytes(r['gold'][0])
        examples = [(words[q],y) for q,y in r['trace']]
        for a in stats:
            for j,raw in enumerate(row[a]['history'],1):
                data = bytes.fromhex(raw)
                if target[:j] in {data[k:k+j] for k in range(0,len(data),j)}:
                    continue
                loss = error(target[:j],examples)
                boundary = error(data[-j:],examples)
                assert loss>=boundary
                kind = 'strict' if loss>boundary else 'tie'
                stats[a][kind] += 1
                stats[a][f'{kind}_{j}'] += 1
                break
            else:
                stats[a]['retained'] += 1
print(json.dumps(stats,indent=2))
