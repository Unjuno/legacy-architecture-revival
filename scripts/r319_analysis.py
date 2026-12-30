"""Separate selection, graph coverage and redistribution effects."""
import json
from pathlib import Path
import sys
import numpy as np

batches = list(map(json.loads,(Path(sys.argv[1])/'batches.jsonl').read_text().splitlines()))
assert len(batches)==36
tasks = [r for b in batches for r in b['tasks']]
out = {}
metrics = {}
for a in ['FP','FU','SP','SU','R']:
    records = [r['arms'][a] for r in tasks]
    metrics[a] = {k:np.array([int(r[k]) for r in records]) for k in ('exact','covered')}
    time = np.array([(b['routes'][a]['ns']+sum(r['arms'][a]['ns'] for r in b['tasks']))/32e6
                     for b in batches])
    delta = metrics[a]['exact']-metrics['FP']['exact']
    groups = {}
    for g in ['narrow','short','prefix','tail','absent']:
        ix = np.array([r['group']==g for r in tasks])
        groups[g] = [int(ix.sum()),int(metrics[a]['covered'][ix].sum()),int(metrics[a]['exact'][ix].sum())]
    out[a] = dict(groups=groups,added=sum(sum(map(len,b['routes'][a]['rows'])) for b in batches),
                  accuracy=np.mean([r['correct']/128 for r in records]),
                  exact=int(metrics[a]['exact'].sum()),covered=int(metrics[a]['covered'].sum()),
                  gained=int(sum(delta>0)),lost=int(sum(delta<0)),ms=time.mean(),
                  min_median_max_ms=np.quantile(time,[0,.5,1]).tolist())
for name,x,y,metric in [('H06','SP','FP','exact'),('H03','SU','SP','covered')]:
    delta = (metrics[x][metric]-metrics[y][metric]).reshape(3,12,32).mean(2)
    bounds = []
    for block,d in enumerate(delta,31801):
        idx = np.random.default_rng(block+319).integers(12,size=(10000,12))
        bounds.append(np.quantile(d[idx].mean(1),[.005,.995]).tolist())
    status = ('PASS' if all(lo>.005 for lo,hi in bounds) else
              'FAIL' if all(hi<.005 for lo,hi in bounds) else 'UNCERTAIN')
    out[name] = dict(ci99=bounds,mean=delta.mean(),
                     decision='UNCERTAIN' if any(lo==hi for lo,hi in bounds) else status)
# Post hoc expected coverage only. Inclusion probability equals
# sampled positions divided by available positions at that level.
expect = dict.fromkeys(('FU','SU','R'),0.0)
with open('results/r318/batches.jsonl') as f:
    for b,old in zip(batches,map(json.loads,f),strict=True):
        sizes = [r['w']-r['n'] for r in old['tasks']]
        for j,r in enumerate(b['tasks']):
            for a in expect:
                if r['group']=='narrow':
                    expect[a] += 1
                elif r['group']!='absent':
                    counts = list(map(len,b['routes'][a]['rows']))
                    expect[a] += sum(counts)/sum(sizes) if a=='R' else counts[j]/sizes[j]
out['posthoc_expected_coverage'] = expect
print(json.dumps(out,indent=2))
