"""R342 paired schedule contrasts. Raw ns, reported ms."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
setup = json.loads((root/'meta.json').read_text())['setup']/512
rng = np.random.default_rng(342)


def cost(row, arm):
    r = row[arm]
    return (setup+r.get('common',row['common'])+r['rank']+r['select']+r['execute'])/1e6


def stats(values):
    x = np.asarray(values)
    return dict(mean=x.mean(), median=np.median(x), minimum=x.min(), maximum=x.max())


def interval(x, ratio=False):
    x = np.asarray(x).reshape(3,-1,2)
    samples = []
    for _ in range(100):
        block = sum(z[rng.integers(len(z),size=(100,len(z)))].mean(1) for z in x)/3
        a,b = block.T
        samples.extend(a/b if ratio else a-b)
    return np.quantile(samples,[.005,.995]).tolist()


with gzip.open(root/'tasks.jsonl.gz','rt') as src:
    rows = list(map(json.loads,src))
timed = [r for r in rows if 'T5' in r]
assert len(rows)==1536 and len(timed)==96
out = {}
for a in 'DQTWU':
    counts = np.array([r[a]['exact'] for r in rows]).reshape(3,-1).sum(1)
    out[a] = dict(exact_by_seed=counts.tolist(), exact=int(counts.sum()),
                  long=np.mean([r[a]['correct']/128 for r in rows]),
                  local_ms=stats([cost(r,a) for r in rows]))
    if a in 'DT':
        out[a]['delayed_ms'] = stats([cost(r,a+'5') for r in timed])
times = [[cost(r,a+'5') for a in 'TD'] for r in timed]
l,h = interval(times,True)
out['ratio'] = out['T']['delayed_ms']['mean']/out['D']['delayed_ms']['mean']
out['ratio_ci'] = [l,h]
for a,margin in [('Q',.005),('U',0),('W',0),('D',-.01)]:
    exact = np.array([[int(r[k]['exact']) for k in ('T',a)] for r in rows])
    lo,hi = interval(exact)
    decision = 'UNCERTAIN'
    if lo < hi and (a!='D' or l<h):
        if lo>margin and (a!='D' or h<.5):
            decision = 'PASS'
        elif hi<margin or (a=='D' and l>.5):
            decision = 'FAIL'
    delta = exact[:,0]-exact[:,1]
    out['T-'+a] = dict(decision=decision, delta=delta.mean(), ci=[lo,hi],
                       gains=int(sum(delta>0)), losses=int(sum(delta<0)),
                       ties=int(sum(delta==0)),
                       changed_last=sum(r['T']['trace'][-1]!=r[a]['trace'][-1] for r in rows))
print(json.dumps(out,indent=2))
