"""Matched conditional tie-resolution analysis."""
import json
from pathlib import Path
import sys
import numpy as np
from test_r266 import records

root = Path(sys.argv[1])
rows = list(records(root/'runs.jsonl'))
screen = list(records(root/'screen.jsonl'))
assert [r['key'] for r in rows]==[a['key'] for a in screen if a['n']]
assert [r['key']//10000 for r in rows]==[s for s in range(27001,27004) for _ in range(128)]
setup = json.loads((root/'meta.json').read_text())['setup_ns']/1e6
common = np.array([r['common_ns'] for r in rows])/1e6
ask = np.array([len(r['target']['trace'])==5 for r in rows])
out = dict(screened=len(screen),setup_ms=setup,common_ms=common.mean(),
           rejects_s=sum(sum(a['ns']) for a in screen if not a['n'])/1e9,
           fifth=int(ask.sum()),different_questions=sum(r['target']['trace']!=r['random']['trace'] for r in rows))
costs = {}
for k in ('active','direct','target','random','matched'):
    arms = [r[k] for r in rows]
    extra = np.array([a['total_ns'] for a in arms])/1e6
    total = costs[k] = common+extra+setup/384
    acc = np.array([a['hits']/2**70 for a in arms])
    out[k] = dict(accuracy=acc.mean(),tied_accuracy=acc[ask].mean(),
        exact=sum(a['exact'] for a in arms),extra_ms=extra.mean(),mean_ms=total.mean(),
        min_median_max_ms=np.quantile(total,[0,.5,1]).tolist(),
        tied_after=sum(a['loss'].count(min(a['loss']))>1 for a in arms),
        cold_ms=common.mean()+extra.mean()+setup)
rng = np.random.default_rng(270)
deltas = {}
for k in ('active','random','direct','matched'):
    d = np.array([(r['target']['hits']-r[k]['hits'])*100/2**70 for r in rows])
    deltas[k] = d
    out['vs_'+k] = dict(pp=d.mean(),by_seed=d.reshape(3,128).mean(1).tolist(),
                        wins_ties_losses=[int(sum(np.sign(d)==s)) for s in (1,0,-1)])
d,c = costs['target'],costs['active']
out['delay_ms_per_fifth'] = dict(parity=(c-d).sum()/ask.sum(),
                                  five_pct=(.95*c-d).sum()/ask.sum())
draws = []
for _ in range(40):
    idx = rng.integers(128,size=(5000,3,128))+128*np.arange(3)[None,:,None]
    ids = idx.reshape(5000,384)
    draws.append(np.stack([deltas['active'][ids].mean(1),deltas['random'][ids].mean(1),
                           d[ids].mean(1)/c[ids].mean(1)],axis=1))
bounds = np.quantile(np.vstack(draws),[1/120,119/120],axis=0)
out['time_ratio'] = dict(point=d.mean()/c.mean())
for k,(lo,hi),limit in zip(('vs_active','vs_random','time_ratio'),bounds.T,(-.5,.1,.95)):
    good,bad = (hi<=limit,lo>limit) if k=='time_ratio' else (lo>=limit,hi<limit)
    out[k].update(ci=[lo,hi],decision='UNCERTAIN' if lo==hi else
                  'PASS' if good else 'FAIL' if bad else 'UNCERTAIN')
print(json.dumps(out,indent=2))
