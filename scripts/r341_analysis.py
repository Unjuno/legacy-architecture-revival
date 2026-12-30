"""Stratified resampling of matched policies, times in ms."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
setup = json.loads((root/'meta.json').read_text())['setup']/2048


def cost(row, arm):
    r = row[arm]
    return (setup+r.get('common', row['common'])+r['rank']+r['select']+r['execute'])/1e6


def stats(x):
    return dict(mean=x.mean(), median=np.median(x), minimum=x.min(), maximum=x.max())


exact, local, delayed, waits, long = [], [], [], [], []
with gzip.open(root/'tasks.jsonl.gz','rt') as src:
    for r in map(json.loads, src):
        exact.append([int(r[a]['exact']) for a in 'DQ'])
        long.append([r[a]['correct']/128 for a in 'DQ'])
        local.append([cost(r,a) for a in 'DQ'])
        if 'D5' in r:
            delayed.append([cost(r,a+'5') for a in 'DQ'])
            waits.append([sum(r[a+'5']['waits'])/1e6 for a in 'DQ'])

rng = np.random.default_rng(341)


def interval(data, ratio=False):
    x = np.array(data).reshape(3,-1,2)
    samples = []
    for _ in range(100):
        block = sum(z[rng.integers(len(z),size=(100,len(z)))].mean(1) for z in x)/3
        d,q = block.T
        samples.extend(q/d if ratio else q-d)
    return np.quantile(samples,[.0125,.9875]).tolist()


lo,hi = interval(exact)
l,h = interval(delayed,True)
decision = 'UNCERTAIN'
if lo < hi and l < h:
    if lo > -.01 and h < .5:
        decision = 'PASS'
    elif hi < -.01 or l > .5:
        decision = 'FAIL'
delta = np.diff(exact).ravel()
out = dict(decision=decision, exact_delta=delta.mean(), exact_ci=[lo,hi],
           ratio=np.mean(delayed,0)[1]/np.mean(delayed,0)[0], ratio_ci=[l,h],
           gains=int(sum(delta>0)), losses=int(sum(delta<0)), ties=int(sum(delta==0)))
for j,a in enumerate('DQ'):
    out[a] = dict(exact_by_seed=np.array(exact)[:,j].reshape(3,-1).sum(1).tolist(),
                  exact=np.mean(exact,0)[j], long=np.mean(long,0)[j],
                  local_ms=stats(np.array(local)[:,j]), delayed_ms=stats(np.array(delayed)[:,j]),
                  waits_ms=stats(np.array(waits)[:,j]))
print(json.dumps(out,indent=2))
