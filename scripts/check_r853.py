"""Exact local losses and posterior risk on archived R852 inputs."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys,json


def audit(root):
    cells = []
    feasible = {}
    for ds in combinations(range(1,6),3):
        for k in range(1,7):
            obs = tuple(0 if d not in ds else (1 if d>=k else -1) for d in range(1,6))
            feasible.setdefault(obs,[]).append(k)
    assert sum(map(len,feasible.values()))==60
    for z,ks in feasible.items():
        mid = (ks[0]+ks[-1])//2
        for d in range(12):
            losses = [sum((d>=a)!=(d>=k) for k in ks) for a in range(1,7)]
            cells.append([z,ks,d,losses,losses[mid-1]-min(losses)])
    arms = ('mid','direct','project','fixed')
    risk = Counter()
    count = 0
    with (root/'runs.jsonl').open() as f:
        for row in map(json.loads,f):
            edges = {e for e,v in zip(combinations(range(12),2),row['x'],strict=True) if v}
            for t in row['q']:
                if len(set(t))==3:
                    continue
                count += 1
                if any(e in edges for e in combinations(t,2)):
                    continue
                u = t[1]
                d = sum(u in e for e in edges)
                ks = feasible[tuple(row['observations'][u])]
                pos = sum(k<=d for k in ks)
                risk['optimal'] += min(pos,len(ks)-pos)/len(ks)
                for a in arms:
                    predicted = d>=row[a]['rules'][u]
                    risk[a] += (len(ks)-pos if predicted else pos)/len(ks)
    assert count==44346
    return dict(status='FAIL' if any(c[-1] for c in cells) else 'PASS',
                contexts=len(feasible),queries=count,
                expected_accuracy={a:1-v/count for a,v in risk.items()},cells=cells)


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'census.json').open('x') as f:
        print(json.dumps(result),file=f)
