"""Evaluate quality and construction separately on audited paired tasks."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
assert len(scores)==len(runs)==384
assert [s['key'] for s in scores]==[r['key'] for r in runs]
arms = ('catalogue','consensus','zero','assisted','direct')
exact = {a:np.array([s[a]['exact'] for s in scores]) for a in arms}
times = {a:np.array([r[a]['ns']+(0 if a=='direct' else r['scan_ns']) for r in runs]) for a in arms}
totals = {}
for a in arms:
    ns = times[a]
    totals[a] = dict(correct=int(exact[a].sum()),minimal=sum(s[a]['minimal'] for s in scores),
                     agreement=np.mean([s[a]['agreement'] for s in scores]),
                     gains=int((exact[a]>exact['catalogue']).sum()),
                     losses=int((exact[a]<exact['catalogue']).sum()),
                     total_ns=int(ns.sum()),median_ns=np.median(ns),span_ns=[int(ns.min()),int(ns.max())])
blocks = []
for i in range(3):
    seed = 21201+i
    sl = slice(i*128,i*128+128)
    assert [s['key'] for s in scores[sl]]==list(range(seed*1000,seed*1000+128))
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    def ci(values):
        return np.quantile(values,[.0125,.9875]).tolist()
    def diff(a,b):
        return ci((exact[a][sl]-exact[b][sl])[ix].mean(1))
    ratio = ci(times['catalogue'][sl][ix].sum(1)/times['direct'][sl][ix].sum(1))
    blocks.append(dict(seed=seed,correct={a:int(exact[a][sl].sum()) for a in arms},
                       direct=[diff('direct','catalogue'),ratio],
                       assisted=[diff('assisted',a) for a in arms[:2]]))


def decide(name,limits):
    lo,hi = np.array([b[name] for b in blocks]).transpose(2,0,1)
    if ((lo>=limits)&(lo<hi)).all():
        return 'PASS'
    return 'FAIL' if (hi<limits).all(axis=0).any() else 'UNCERTAIN'


historical = json.loads(Path('results/r181/meta.json').read_text())
result = dict(direct=decide('direct',[-.01,2]),assisted=decide('assisted',[.01,.01]),
              totals=totals,blocks=blocks,eligible=sum(s['eligible'] for s in scores),
              included=sum(s['included'] for s in scores),tied=sum(s['ties']>1 for s in scores),
              truncated_possible=sum(s['ties']==1024 for s in scores),
              training_ns=historical['data_ns']+sum(v['ns'] for v in historical['fits'].values()))
with (root/'summary.json').open('x') as out:
    json.dump(result,out,indent=2)
print(result)
