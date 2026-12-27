"""R343 paired schedule contrasts. Raw ns, reported ms."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
setup = json.loads((root/'meta.json').read_text())['setup']/1024
rng = np.random.default_rng(343)


def cost(row, arm):
    r = row[arm]
    return (setup+r.get('common',row['common'])+r['rank']+r['select']+r['execute'])/1e6


def stats(values):
    x = np.asarray(values,dtype=float)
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
assert len(rows)==3072 and len(timed)==96
out = {}
for a in 'DTW':
    counts = np.array([r[a]['exact'] for r in rows]).reshape(3,-1).sum(1)
    out[a] = dict(exact_by_seed=counts.tolist(), exact=int(counts.sum()),
                  long=np.mean([r[a]['correct']/128 for r in rows]),
                  local_ms=stats([cost(r,a) for r in rows]))
    out[a]['delayed_ms'] = stats([cost(r,a+'5') for r in timed])
rss = json.loads((root/'rss.json').read_text())
for a in 'DTW':
    peaks = [r['peak_kib']['full'] for r in rss if r['arm']==a]
    assert len(peaks)==3
    out[a]['peak_kib'] = stats(peaks)
    out[a]['exceeds_D_max'] = bool(max(peaks)>out["D"]["peak_kib"]["maximum"])

for a,b in ('TD','WD','TW'):
    exact = np.array([[int(r[k]['exact']) for k in (a,b)] for r in rows])
    lo,hi = interval(exact)
    delta = exact[:,0]-exact[:,1]
    rec = dict(delta=delta.mean(), ci=[lo,hi], gains=int(sum(delta>0)),
               losses=int(sum(delta<0)), ties=int(sum(delta==0)))
    if b=='D':
        times = [[cost(r,k+'5') for k in (a,b)] for r in timed]
        l,h = interval(times,True)
        rec.update(ratio=out[a]['delayed_ms']['mean']/out[b]['delayed_ms']['mean'],
                   ratio_ci=[l,h])
    margin = -.01 if b=='D' else 0
    decision = 'UNCERTAIN'
    if lo<hi and (b!='D' or l<h):
        if lo>margin and (b!='D' or h<.5):
            decision = 'PASS'
        elif hi<margin or (b=='D' and l>.5):
            decision = 'FAIL'
    out[a+'-'+b] = dict(rec,decision=decision)
print(json.dumps(out,indent=2))
