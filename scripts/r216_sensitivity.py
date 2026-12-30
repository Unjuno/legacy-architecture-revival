"""Conditional expectations varying only the extra label's flip probability."""
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'scores.jsonl').open()))
assert len(rows)==1536


def sensitivity(group):
    pairs = [s for s in group if s['pair']]
    eligible = [s for s in pairs if s['eligible']]
    fixed = sum(s['base'] for s in group if not s['pair'])
    assert all(s['base']==0 for s in pairs if not s['eligible'])
    weights = [(511-s['separators'])/511 for s in eligible]
    assert sum(weights)>0
    threshold = 1-sum(w*s['base'] for w,s in zip(weights,eligible))/sum(weights)
    curve = []
    for p in (0,.05,.1,.2,.3,.4,.5):
        target = fixed+len(eligible)*(1-p)
        random = fixed+sum(w*s['base']+(1-w)*(1-p) for w,s in zip(weights,eligible))
        gap = (target-random)/len(group)
        assert abs(gap-(threshold-p)*sum(weights)/len(group))<1e-12
        curve.append(dict(p=p,target=target,random=random,gap=gap))
    return dict(threshold=threshold,curve=curve)


result = {str(seed):sensitivity([s for s in rows if s['key']//1000==seed])
          for seed in range(21601,21604)}
result['overall'] = sensitivity(rows)
with (root/'sensitivity.json').open('x') as out:
    json.dump(result,out,indent=2)
print(result['overall'])
