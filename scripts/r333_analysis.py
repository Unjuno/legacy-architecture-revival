"""Paired recovery, timing and movement relative to the 48-answer baselines."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
old = list(map(json.loads,Path('results/r332/tasks.jsonl').read_text().splitlines()))
assert len(rows)==len(old)==384
out,exact = {},{}
for a,k in [('W48','512'),('I48','I')]:
    exact[a] = np.array([int(r[k]['exact']) for r in old])
    out[a] = int(exact[a].sum())
for a in ['WR','WT','IR','IT']:
    group = [r[a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in group])
    rec = out[a] = dict(exact=int(exact[a].sum()),word=np.mean([s['correct']/128 for s in group]),
                        ties=sum(s['ties']>1 for s in group),
                        changed_query=sum(s['reply']!=r['trace'][47] for s,r in zip(group,old)))
    if a[0]=='W':
        times = np.array([(r['build']+s['acquire']+s['execute'])/1e6 for r,s in zip(rows,group)])
        rec.update(mean_ms=times.mean(),min_median_max_ms=np.quantile(times,[0,.5,1]).tolist())
for a,b in [('WT','WR'),('WT','W48'),('IT','IR'),('IR','I48'),('IT','I48')]:
    delta = exact[a]-exact[b]
    rec = out[a+'-'+b] = dict(gained=int(sum(delta>0)),lost=int(sum(delta<0)),gap=delta.mean())
    if a=='WT':
        intervals = []
        for j,block in enumerate(delta.reshape(3,128)):
            idx = np.random.default_rng(33301+j).integers(128,size=(10000,128))
            intervals.append(np.quantile(block[idx].mean(1),[.005,.995]).tolist())
        status = 'UNCERTAIN'
        if all(l<u for l,u in intervals):
            if all(l>.02 for l,u in intervals):
                status = 'PASS'
            elif all(u<.02 for l,u in intervals):
                status = 'FAIL'
        rec.update(intervals=intervals,status=status)
out['IR_changed_model'] = sum(r['IR']['model']!=o['I']['model'] for r,o in zip(rows,old))
print(json.dumps(out,indent=2))
