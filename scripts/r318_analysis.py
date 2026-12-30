"""Paired bootstrap over complete routing batches."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
setup = json.loads((root/'meta.json').read_text())['setup']
rows = list(map(json.loads,(root/'batches.jsonl').read_text().splitlines()))
assert len(rows)==36
exact,times,out = {},{},{}
for a in 'NWHRL':
    recs = [r['arms'][a] for b in rows for r in b['tasks']]
    exact[a] = np.array([int(r['exact']) for r in recs]).reshape(36,32)
    total = []
    for b in rows:
        cost = b['routes'][a]['ns']+setup/12
        for r in b['tasks']:
            cost += r['observe']+r['scan']+r['arms'][a]['active']+r['arms'][a]['execute']
        total.append(cost/32e6)
    times[a] = np.array(total)
    delta = exact[a]-exact['N']
    out[a] = dict(expanded=sum(len(b['routes'][a]['wide']) for b in rows),
                  mean_size=np.mean([r['size'] for r in recs]),
                  exact=int(exact[a].sum()),accuracy=np.mean([r['correct']/128 for r in recs]),
                  gained=int((delta>0).sum()),lost=int((delta<0).sum()),
                  route_ms=np.mean([b['routes'][a]['ns'] for b in rows])/32e6,
                  active_ms=np.mean([r['active'] for r in recs])/1e6,
                  total_ms=times[a].mean(),batch_min_median_max_ms=np.quantile(times[a],[0,.5,1]).tolist())
gaps,ratios = [],[]
expected = []
for i,b in enumerate(rows):
    k = len(b['routes']['R']['wide'])
    n = len(b['routes']['W']['wide'])
    assert all(len(b['routes'][a]['wide'])==k for a in 'HL')
    expected.append(exact['N'][i].sum()+k/max(n,1)*(exact['W'][i]-exact['N'][i]).sum())
delta = (exact['H'].sum(1)-np.array(expected))/32
for j in range(3):
    idx = 12*j+np.random.default_rng(31801+j+318).integers(12,size=(10000,12))
    gaps.append(np.quantile(delta[idx].mean(1),[.005,.995]).tolist())
    ratios.append(np.quantile(times['H'][idx].mean(1)/times['R'][idx].mean(1),[.005,.995]).tolist())
out['H06'] = dict(ci99=gaps,mean=delta.mean(),
    decision='PASS' if all(lo>.005 for lo,hi in gaps) else 'FAIL' if all(hi<.005 for lo,hi in gaps) else 'UNCERTAIN')
out['H09'] = dict(ci99=ratios,ratio=times['H'].mean()/times['R'].mean(),
    decision='PASS' if all(hi<1.05 for lo,hi in ratios) else 'FAIL' if all(lo>1.05 for lo,hi in ratios) else 'UNCERTAIN')
for name,bounds in [('H06',gaps),('H09',ratios)]:
    if any(lo==hi for lo,hi in bounds):
        out[name]['decision'] = 'UNCERTAIN'
from math import comb
from collections import defaultdict
dist = {0:1.0}
for i,batch in enumerate(rows):
    eligible = batch['routes']['W']['wide']
    effects = (exact['W'][i]-exact['N'][i])[eligible]
    plus,minus = int(sum(effects>0)),int(sum(effects<0))
    zero = len(eligible)-plus-minus
    k = len(batch['routes']['R']['wide'])
    updated = defaultdict(float)
    for g in range(min(k,plus)+1):
        for l in range(min(k-g,minus)+1):
            prob = comb(plus,g)*comb(minus,l)*comb(zero,k-g-l)/comb(len(eligible),k)
            if prob:
                for count,p in dist.items():
                    updated[count+g-l] += p*prob
    dist = updated
assert abs(sum(dist.values())-1)<1e-10
out['random'] = dict(expected_exact=out['N']['exact']+sum(x*p for x,p in dist.items()),
    chance_at_least_observed_H=sum(p for x,p in dist.items() if x>=out['H']['exact']-out['N']['exact']),
    gain_probabilities=dict(sorted(dist.items())))
assert np.isclose(sum(expected),out['random']['expected_exact'])
print(json.dumps(out,indent=2))
