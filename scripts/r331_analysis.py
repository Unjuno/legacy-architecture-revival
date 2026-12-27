"""Paired effects and mutually exclusive first failure categories."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from test_r310 import fit
from itertools import product

words = [w for n in range(9) for w in product((0,1),repeat=n)]
root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
with open('results/r327_retry/tasks.jsonl') as f:
    old = [r for i,r in enumerate(map(json.loads,f)) if i%448>=256]
assert len(rows)==len(old)==576
exact,out = {},{}
for a in 'BEM':
    exact[a] = np.array([int(row[a]['exact']) for row in rows])
    counts = Counter()
    times = []
    for row,r in zip(rows,old):
        rec = row[a]
        times.append((r['supply']+row['build']+rec['select']+rec['execute'])/1e6)
        data = bytes.fromhex(row['bank'])
        bank = [data[j:j+10] for j in range(0,len(data),10)]
        target = bytes(r['gold'][0])
        if target not in bank:
            counts['missing'] += 1
        elif target==bytes.fromhex(rec['model'])[:10]:
            counts['exact' if rec['exact'] else 'mask'] += 1
        else:
            scores = rec['totals']
            if a=='B' or rec['fallback']:
                examples = [(words[q],y) for q,y in r['trace']]
                scores = [-fit(t,examples)[0] for t in bank]
            counts['tied' if scores[bank.index(target)]==max(scores) else 'strict'] += 1
    assert counts['exact']==exact[a].sum()
    out[a] = dict(word=np.mean([row[a]['correct']/128 for row in rows]),counts=counts,
                  fallback=sum(row[a]['fallback'] for row in rows),
                  mean_ms=np.mean(times),min_median_max=np.quantile(times,[0,.5,1]).tolist(),
                  select_ms=np.mean([row[a]['select'] for row in rows])/1e6)
for name,a,b in [('H06','E','B'),('H02','M','E')]:
    d = exact[a]-exact[b]
    intervals = []
    for j,block in enumerate(d.reshape(3,192)):
        idx = np.random.default_rng(33101+j).integers(192,size=(10000,192))
        intervals.append(np.quantile(block[idx].mean(1),[.005,.995]).tolist())
    status = 'UNCERTAIN'
    if all(l<u for l,u in intervals):
        if all(l>.02 for l,u in intervals):
            status = 'PASS'
        elif all(u<.02 for l,u in intervals):
            status = 'FAIL'
    out[name] = dict(gained=int(sum(d>0)),lost=int(sum(d<0)),gap=d.mean(),intervals=intervals,status=status)
print(json.dumps(out,indent=2))
