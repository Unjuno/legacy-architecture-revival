"""Contrast downstream agreement and exact recovery on identical tasks."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
assert len(scores)==len(runs)==384
assert [s['key'] for s in scores]==[r['key'] for r in runs]
arms = ('catalogue','consensus','direct','assisted','zero','short','long')
metrics = ('agreement','exact')
values = {a:np.array([[s[a][m] for m in metrics] for s in scores]) for a in arms}
totals = {}
for a in arms:
    ns = np.array([r[a]['ns']+(0 if a=='direct' else r['scan_ns']) for r in runs])
    delta = values[a]-values['consensus']
    totals[a] = dict(correct=int(values[a][:,1].sum()),agreement=values[a][:,0].mean(),
                     gains=(delta>0).sum(0).tolist(),losses=(delta<0).sum(0).tolist(),
                     same=sum(r[a]['model']==r['consensus']['model'] for r in runs),
                     total_ns=int(ns.sum()),median_ns=np.median(ns),span_ns=[int(ns.min()),int(ns.max())])
blocks = []
diff = values['long']-values['consensus']
for i in range(3):
    seed = 21401+i
    sl = slice(i*128,i*128+128)
    assert [s['key'] for s in scores[sl]]==list(range(seed*1000,seed*1000+128))
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    ci = np.quantile(diff[sl][ix].mean(1),[.0125,.9875],axis=0).T
    blocks.append(dict(seed=seed,means={a:values[a][sl].mean(0).tolist() for a in arms},
                       delta=diff[sl].mean(0).tolist(),ci=ci.tolist()))
lo,hi = np.array([b['ci'] for b in blocks]).transpose(2,0,1)
limits = [.01,-.01]
decision = ('PASS' if ((lo>=limits)&(hi>lo)).all() else
            'FAIL' if (hi<limits).all(axis=0).any() else 'UNCERTAIN')
result = dict(decision=decision,metrics=metrics,totals=totals,blocks=blocks,
              eligible=sum(s['eligible'] for s in scores),tied=sum(s['ties']>1 for s in scores),
              possibly_truncated=sum(s['ties']==1024 for s in scores))
with (root/'summary.json').open('x') as out:
    json.dump(result,out,indent=2)
print(decision,result['eligible'],result['tied'],result['possibly_truncated'])
for a,t in totals.items():
    print(a,t['correct'],round(t['agreement'],6),t['gains'],t['losses'],t['same'],t['total_ns'])
for b in blocks:
    print(b['seed'],b['delta'],b['ci'])
