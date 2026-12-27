"""Paired block decisions and setup amortization."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
prior = json.loads(Path('results/r181/meta.json').read_text())
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==384
report = dict(blocks=[],banks={})
exact,accuracy = {},{}
for a in 'CEL':
    banks = [r['data'][a] for r in rows]
    info = dict(covered=sum(b['covered'] for b in banks),
                saturated=sum(b['saturated'] for b in banks),replay={})
    for b in 'CEL':
        recs = [r['replay'][b] for r in banks]
        x = np.array([int(r['exact']) for r in recs])
        y = np.array([r['correct']/128 for r in recs])
        info['replay'][b] = dict(exact=int(x.sum()),accuracy=y.mean())
        if a==b:
            exact[a],accuracy[a] = x,y
    fixed = []
    for j in range(3):
        fixed.append(dict(C=meta['catalogue_ns'],
                          E=prior['data_ns']+meta['prior_ns'],
                          L=prior['data_ns']+prior['fits'][str(18101+j)]['ns']+
                          meta['fits'][str(29801+j)])[a])
    local = np.array([r['shared']+b['build']+b['query'] for r,b in zip(rows,banks)])/1e6
    info.update(local_ms=[local.mean(),*np.quantile(local,[0,.5,1])],
                mean_build_ms=np.mean([b['build'] for b in banks])/1e6,
                mean_query_ms=np.mean([b['query'] for b in banks])/1e6,
                fixed_ms=np.mean(fixed)/1e6,
                total_ms={n:local.mean()+np.mean(fixed)/1e6/n for n in (1,128)})
    report['banks'][a] = info

values = dict(H10=exact['L']-exact['E'],H06=accuracy['L']-accuracy['C'],Q=accuracy['L'])
for j in range(3):
    seed = 29801+j
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    block = dict(seed=seed)
    for h,v in values.items():
        d = v[j*128:j*128+128]
        block[h] = dict(pp=[100*d.mean(),*np.quantile(100*d[ix].mean(1),[.005,.995])],
                        signs=[int(sum(k)) for k in (d>0,d<0,d==0)])
    report['blocks'].append(block)
for h,target in dict(H10=5,H06=-1,Q=95).items():
    _,lo,hi = np.array([b[h]['pp'] for b in report['blocks']]).T
    report[h] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(lo>=target)
                 else 'FAIL' if all(hi<target) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
