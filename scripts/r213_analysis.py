"""Evaluate matched marginal scoring against both frozen network controls."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
assert len(scores)==len(runs)==384
assert [s['key'] for s in scores]==[r['key'] for r in runs]
with np.load('results/r181/train.npz') as data:
    y = data['y']
assert [np.count_nonzero(col) for col in y.T]==json.loads((root/'fit.json').read_text())['counts']
arms = ('catalogue','consensus','direct','assisted','zero','empirical','categorical')
exact = {a:np.array([s[a]['exact'] for s in scores]) for a in arms}
random = np.array([s['eligible']/s['ties'] for s in scores])
totals = {}
for a in arms:
    ns = np.array([r[a]['ns']+(0 if a=='direct' else r['scan_ns']) for r in runs])
    delta = exact['empirical']-exact[a]
    totals[a] = dict(correct=int(exact[a].sum()),minimal=sum(s[a]['minimal'] for s in scores),
                     agreement=np.mean([s[a]['agreement'] for s in scores]),
                     empirical_gains=int((delta>0).sum()),empirical_losses=int((delta<0).sum()),
                     same=sum(r[a]['model']==r['empirical']['model'] for r in runs),
                     total_ns=int(ns.sum()),median_ns=np.median(ns),span_ns=[int(ns.min()),int(ns.max())])
blocks = []
for i in range(3):
    seed = 21301+i
    sl = slice(i*128,i*128+128)
    assert [s['key'] for s in scores[sl]]==list(range(seed*1000,seed*1000+128))
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    ci = {}
    for a in ('assisted','zero'):
        delta = (exact['empirical']-exact[a])[sl]
        ci[a] = np.quantile(delta[ix].mean(1),[.0125,.9875]).tolist()
    blocks.append(dict(seed=seed,correct={a:int(exact[a][sl].sum()) for a in arms},
                       random=random[sl].sum(),ci=ci))
passed = all(-.01<=lo<hi for b in blocks for lo,hi in b['ci'].values())
failed = any(all(b['ci'][a][1]<-.01 for b in blocks) for a in ('assisted','zero'))
result = dict(decision='PASS' if passed else 'FAIL' if failed else 'UNCERTAIN',
              totals=totals,blocks=blocks,random=random.sum(),
              eligible=sum(s['eligible'] for s in scores),tied=sum(s['ties']>1 for s in scores),
              possibly_truncated=sum(s['ties']==1024 for s in scores))
with (root/'summary.json').open('x') as out:
    json.dump(result,out,indent=2)
print(result['decision'],result['random'],result['eligible'],result['tied'],result['possibly_truncated'])
for a,t in totals.items():
    print(a,t['correct'],round(t['agreement'],5),t['empirical_gains'],t['empirical_losses'],t['same'],t['total_ns'])
for b in blocks:
    print(b)
