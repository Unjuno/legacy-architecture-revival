"""Post hoc unresolved observation counts at each retained frontier."""
from itertools import product
import json
from pathlib import Path
import sys
import numpy as np

words = [w for n in range(9) for w in product((0,1),repeat=n)]
source = Path('results/r327_retry')
root = Path(sys.argv[1])
totals = {a:np.zeros(10) for a in 'CHBG'}
with (source/'tasks.jsonl').open() as f,(root/'tasks.jsonl').open() as g:
    subset = (r for i,r in enumerate(map(json.loads,f)) if 128<=i%448<256)
    for i,(r,row) in enumerate(zip(subset,map(json.loads,g),strict=True)):
        assert r['key']==row['key']
        paths = [words[q] for q,_ in r['trace']]
        for a,total in totals.items():
            for depth,raw in enumerate(row[a]['history'],1):
                data = bytes.fromhex(raw)
                count = 0
                for start in range(0,len(data),depth):
                    for w in paths:
                        state = 0
                        for bit in w:
                            at = 2*state+bit
                            if at>=depth:
                                count += 1
                                break
                            state = data[start+at]
                total[depth-1] += count/(len(data)//depth)
assert i==383
print(json.dumps({a:(v/384).tolist() for a,v in totals.items()},indent=2))
