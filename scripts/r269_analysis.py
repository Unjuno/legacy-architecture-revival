"""Matched full build and uniform quality contrasts."""
import json
from pathlib import Path
import sys
import numpy as np
from test_r266 import records

root = Path(sys.argv[1])
rows = list(records(root/'runs.jsonl'))
screen = list(records(root/'screen.jsonl'))
assert [r['key'] for r in rows]==[a['key'] for a in screen if a['n']]
assert [r['key']//10000 for r in rows]==[s for s in range(26901,26904) for _ in range(128)]
setup = json.loads((root/'meta.json').read_text())['setup_ns']/1e6
common = np.array([r['common_ns'] for r in rows])/1e6
report = dict(screened=len(screen),setup_ms=setup,common_ms=common.mean(),
              rejects_s=sum(sum(a['ns']) for a in screen if not a['n'])/1e9,
              majority=sum(len(r['active']['bank'])==26 for r in rows))
for k in 'jdc':
    scores = [sum(a==b for a,b in zip(bytes.fromhex(r['held']['truth']),
              bytes.fromhex(r['held']['labels'][k]),strict=True))/64 for r in rows]
    report[k+'_held']=np.mean(scores)


def costs(name):
    arms = [r[name] for r in rows]
    extra = np.array([a['total_ns'] for a in arms])/1e6
    total = common+extra+setup/384
    report[name] = dict(accuracy=sum(a['hits'] for a in arms)/(384*2**70),
        exact=sum(a['exact'] for a in arms),extra_ms=extra.mean(),
        stages_ms={k:np.mean([a[k+'_ns'] for a in arms])/1e6
                   for k in ('ask','score','pack','compile')},
        mean_ms=total.mean(),min_median_max_ms=np.quantile(total,[0,.5,1]).tolist(),
        cold_ms=common.mean()+extra.mean()+setup)
    return total


d,c = costs('direct'),costs('active')
diff = np.array([(r['direct']['hits']-r['active']['hits'])*100/2**70 for r in rows])
idx = np.random.default_rng(269).integers(128,size=(10000,3,128))
idx = (idx+128*np.arange(3)[None,:,None]).reshape(10000,384)
for label,point,draws in [('gain_pp',diff.mean(),diff[idx].mean(1)),
                          ('time_ratio',d.mean()/c.mean(),d[idx].mean(1)/c[idx].mean(1))]:
    lo,hi = np.quantile(draws,[.0125,.9875])
    good,bad = (lo>=-.5,hi<-.5) if label=='gain_pp' else (hi<=.95,lo>.95)
    report[label]=dict(point=point,ci=[lo,hi],
        decision='PASS' if good else 'FAIL' if bad else 'UNCERTAIN')
report['wins_ties_losses'] = [int(sum(np.sign(diff)==s)) for s in (1,0,-1)]
report['by_seed_pp'] = diff.reshape(3,128).mean(1).tolist()
report['by_seed_ratio'] = (d.reshape(3,128).mean(1)/c.reshape(3,128).mean(1)).tolist()
print(json.dumps(report,indent=2))
