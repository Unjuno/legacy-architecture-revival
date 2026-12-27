"""Fixed answer budgets. Intervals apply to four answers only."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
base = list(map(json.loads,Path('results/r295/tasks.jsonl').read_text().splitlines()))
assert len(rows)==len(base)==384
report = dict(blocks=[],budgets={})
values = {}
for n in (0,1,4,8):
    summary = {}
    for arm in ('ED','ER','LD','LR'):
        if not n:
            items = [r[arm[0]]['choices']['F'] for r in base]
        else:
            items = [r[arm]['steps'][n-1] for r in rows]
        exact = np.array([r['exact'] for r in items],int)
        values[n,arm] = exact
        delta = exact-values[0,arm]
        rec = dict(exact=int(exact.sum()),accuracy=np.mean([r['correct']/128 for r in items]),
                   vs_zero=[int(sum(delta==k)) for k in (1,-1,0)])
        if n:
            phases = [[r[arm]['setup']]+[sum(step[k] for step in r[arm]['steps'][:n])
                       for k in ('ask','oracle','update')] for r in rows]
            us = np.array(phases)/1000
            rec.update(mean_phase_us=us.mean(0).tolist(),mean_us=us.sum(1).mean(),
                       min_median_max_us=np.quantile(us.sum(1),[0,.5,1]).tolist())
        summary[arm] = rec
    report['budgets'][n] = summary
tests = dict(H06=('LD','LR'),H02=('ED','ER'),H10=('LD','ED'))
for j in range(3):
    seed = 29401+j
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    block = dict(seed=seed)
    for h,(a,b) in tests.items():
        d = (values[4,a]-values[4,b])[128*j:128*j+128]
        block[h] = dict(pp=[100*d.mean(),*np.quantile(100*d[ix].mean(1),[.005,.995])],
                        changes=[int(sum(d==k)) for k in (1,-1,0)])
    report['blocks'].append(block)
for h in tests:
    _,lo,hi = np.array([b[h]['pp'] for b in report['blocks']]).T
    report[h] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(lo>=5)
                 else 'FAIL' if all(hi<5) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
