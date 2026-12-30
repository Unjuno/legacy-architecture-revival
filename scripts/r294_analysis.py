"""Task-level recovery, inclusion and phase summaries."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
out = dict(prefix={},blocks=[],cost_ms={})
for n in ('1024',):
    panel = {'C':[r['data']['C'] for r in rows]}
    for a in 'ELBA':
        for b in 'J':
            panel[a+b] = [r['data'][a]['arms'][b]['records'][n] for r in rows]
    scores = {}
    for name,items in panel.items():
        rec = dict(exact=sum(t['exact'] for t in items),
                   accuracy=np.mean([t['correct']/128 for t in items]),
                   errors=sum(t['errors'] for t in items))
        if name!='C':
            rec.update(covered=sum(t['covered'] for t in items),
                       unique=np.mean([t['unique'] for t in items]))
        scores[name] = rec
    out['prefix'][n] = scores

for name in panel:
    times = []
    for r in rows:
        arm = r['data'][name[0]]
        build = (arm['build_ns'] if name=='C' else
                 arm['draw_ns']+arm['score_ns']+arm['arms'][name[1]]['select_ns'])
        times.append((r['acquire_ns']+build)/1e6)
    out['cost_ms'][name] = [np.mean(times),*np.quantile(times,[0,.5,1])]

for j in range(3):
    seed = 29401+j
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    block = dict(seed=seed)
    for h,arm,control,field in [('H02','EJ','BJ','exact'),('H10','LJ','EJ','exact'),
                                ('H06','LJ','AJ','exact')]:
        d = np.array([int(a[field])-int(b[field]) for a,b in
                      zip(panel[arm],panel[control])])[128*j:128*j+128]
        block[h] = dict(pp=[100*d.mean(),*np.quantile(100*d[ix].mean(1),[.005,.995])],
                        changes=[int(sum(d==k)) for k in [1,-1,0]])
    out['blocks'].append(block)
for h in ('H02','H10','H06'):
    _,lo,hi = np.array([b[h]['pp'] for b in out['blocks']]).T
    out[h] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(lo>=5)
              else 'FAIL' if all(hi<5) else 'UNCERTAIN')
out['expanded_mean'] = {a:np.mean([r['data'][a]['expanded'] for r in rows],0).tolist()
                        for a in 'BAEL'}
print(json.dumps(out,indent=2))
