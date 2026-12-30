"""Counterfactual label repair on R130. Same CLI convention as R130."""
from collections import deque
import json
from pathlib import Path
import sys
import time
import numpy as np
from r129 import b, bounded

m = b.m


def witness(left, right):
    todo = deque([(0,0,'')])
    seen = set()
    while todo:
        i,j,w = todo.popleft()
        if (i,j) in seen:
            continue
        seen.add((i,j))
        if ((left[1] >> i) ^ (right[1] >> j)) & 1:
            return w
        for a,ch in enumerate('ab'):
            todo.append((left[0][2*i+a],right[0][2*j+a],w+ch))
    return None


out = Path(sys.argv[2])
out.mkdir()
cat = m.build_catalog()
_,_,b.ref.table,b.positive,b.full = m.outcome_table(cat)
b.shortlist = bounded
cols = b.ref.table.T.copy()
for seed in range(13001,13004):
    labels = json.load(open(f'results/r123/{seed-700}.fit'))[1]
    prior = np.bincount(labels,minlength=511)+1
    with (out/f'{seed}.jsonl').open('x') as f:
        for line in open(f'results/r130/{seed}.jsonl'):
            row = json.loads(line)
            t = row['target']
            for arm in ('eight','hybrid','teacher'):
                z = row[arm]
                q,y = np.array(z['trace']).T
                gold = cols[q,t]
                bad = np.flatnonzero(y!=gold)
                loss = (cols[q]!=y[:,None]).sum(axis=0,dtype=np.int16)
                assert loss.argmin()==z['chosen']
                singles = {int(j):int((loss+1-2*(cols[q[j]]!=y[j])).argmin()) for j in bad}
                valid = np.flatnonzero((cols[q]==gold[:,None]).all(axis=0))
                clean,trace = b.packed(row['key'],lambda x:int(cols[x,t]),
                                       128 if arm=='teacher' else 8,prior if arm=='hybrid' else None)
                w = witness(cat[t],cat[z['chosen']])
                assert (w is None)==z['exact']
                print(json.dumps(dict(key=row['key'],arm=arm,target=t,chosen=z['chosen'],
                      shortest=w,perfect64=z['agree']==2**64,singles=singles,
                      fixed=int(valid[0]),consistent=len(valid),adaptive=clean,trace=trace)),file=f)
            assert time.process_time()<180
print(time.process_time())
