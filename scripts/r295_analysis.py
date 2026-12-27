"""Paired selector outcomes on archived pools."""
from pathlib import Path
import json
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384


def stats(ns):
    us = np.asarray(ns)/1000
    return [us.mean(),*np.quantile(us,[0,.5,1])]


report = dict(blocks=[])
for a in 'BAEL':
    counts = [len(r[a]['ties'])//22 for r in rows]
    panel = {s:[r[a]['choices'][s] for r in rows] for s in 'FSVN'}
    summary = dict(multiple=sum(n>1 for n in counts),max_ties=max(counts),
                   extract_us=stats([r[a]['extract_ns'] for r in rows]))
    for s,items in panel.items():
        summary[s] = dict(exact=sum(t['exact'] for t in items),
                          accuracy=np.mean([t['correct']/128 for t in items]),
                          select_us=stats([t['ns'] for t in items]))
    report[a] = summary

tests = [('H02','S','F','exact',5),('H06','V','S','correct',1),('H10','N','S','exact',5)]
for j in range(3):
    seed = 29401+j
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    block = dict(seed=seed)
    for h,u,v,field,target in tests:
        pairs = list(zip(panel[u],panel[v]))[j*128:j*128+128]
        d = np.array([int(x[field])-int(y[field]) for x,y in pairs])*100.
        if field=='correct':
            d /= 128
        block[h] = dict(pp=[d.mean(),*np.quantile(d[ix].mean(1),[.005,.995])],
                        changes=[int(sum(k)) for k in (d>0,d<0,d==0)])
    report['blocks'].append(block)
for h,u,v,field,target in tests:
    _,lo,hi = np.array([b[h]['pp'] for b in report['blocks']]).T
    report[h] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(lo>=target)
                 else 'FAIL' if all(hi<target) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
