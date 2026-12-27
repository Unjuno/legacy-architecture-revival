"""Exact cutoff probabilities, independent allocation replay and paired bootstrap."""
import sys,json
from pathlib import Path
import numpy as np


def probability(scores):
    threshold = np.partition(scores,-32,axis=-1)[...,-32,None]
    better = scores>threshold
    equal = scores==threshold
    fraction = (32-better.sum(-1,keepdims=True))/equal.sum(-1,keepdims=True)
    weights = better+fraction*equal
    assert np.allclose(weights.sum(-1),32)
    return weights


root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'scores.jsonl').open()))
logs = list(map(json.loads,(root/'runs.jsonl').open()))
plans = json.load(open(root/'allocation.json'))
assert len(rows)==len(logs)==384 and len(plans)==3
report = dict(common_ms=np.mean([x['scan_ns']+x['48']['extend_ns'] for x in logs])/1e6)
seed0 = logs[0]["key"]//1000
assert seed0 in (19001,19101)
new = seed0 == 19101
left,right,target = ("L","M",.01) if new else ("M","T",.02)
bounds = []
for i,plan in enumerate(plans):
    seed = seed0+i
    sl = slice(128*i,128*(i+1))
    batch = rows[sl]
    gap,d,a,mass = np.array([[r[k] for k in ('gap','48','56','mass')] for r in batch]).T
    scores = dict(T=(gap==0).astype(int),M=-gap,R=np.zeros(128,int),L=mass)
    if new:
        for base in (4,9,19,49):
            values = []
            for log in logs[sl]:
                ranked = sorted(log["48"]["loss"])
                values.append(sum(base**(8+ranked[0]-v) for v in ranked[1:] if v-ranked[0]<=8))
            scores[str(base)] = np.array(values,dtype=np.int64)
    order = np.random.default_rng(seed+500000).permutation(128)
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    b = report[seed] = dict(stop=int(d.sum()),all=int(a.sum()),ties=int(sum(gap==0)))
    delta = a-d
    extension = np.array([r['56']['extend_ns'] for r in logs[sl]])
    for arm,score in scores.items():
        chosen = sorted(map(int,order),key=lambda k:-int(score[k]))[:32]
        assert plan[arm]['chosen']==chosen and plan[arm]['priority']==score.tolist()
        p = probability(score)
        b[arm] = dict(expected=d.sum()+p@delta,actual=int(d.sum()+delta[chosen].sum()),
                      wins=p@(delta>0),losses=p@(delta<0),
                      cutoff=int(score[chosen[-1]]),selection_ms=plan[arm]['ns']/1e6,
                      expected_extension_ms=p@extension/1e6,actual_extension_ms=extension[chosen].sum()/1e6)
    draw = ((probability(scores[left][ix])-probability(scores[right][ix]))*delta[ix]).mean(1)
    ci = np.quantile(draw,[.025,.975]).tolist()
    b['gain'] = (b[left]['expected']-b[right]['expected'])/128
    b['ci'] = ci
    bounds.append(ci)
report['decision'] = ('PASS' if all(target<=l<h for l,h in bounds) else
                      'FAIL' if all(h<target for l,h in bounds) else 'UNCERTAIN')
report['gaps'] = {}
for gap in sorted(set(r['gap'] for r in rows)):
    sub = [r for r in rows if r['gap']==gap]
    report['gaps'][gap] = dict(n=len(sub),wrong=sum(1-r['48'] for r in sub),
        absent=sum(not r['included'] for r in sub),wins=sum(r['56']>r['48'] for r in sub),
        losses=sum(r['56']<r['48'] for r in sub))
print(json.dumps(report,indent=2))
