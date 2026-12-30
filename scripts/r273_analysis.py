"""Whole-path ratio and descriptive conditional contrasts."""
import json
from pathlib import Path
import sys
import numpy as np
from test_r266 import records

root = Path(sys.argv[1])
rows = list(records(root/'runs.jsonl'))
assert [r['key'] for r in rows]==[s*10000+i for s in range(27301,27304) for i in range(512)]
meta = json.loads((root/'meta.json').read_text())
extra = np.array([bool(r['evidence']['extra']) for r in rows])
vote = np.array([len(r['reference']['bank'])>26 for r in rows])
assert np.all(extra>=vote)
out = dict(ambiguous=int(extra.sum()),residual=int(vote.sum()),
           changed=sum(r['reference']['table']!=r['direct']['table'] for r in rows),
           mismatch=sum(any(r['reference'][k]!=r['grouped'][k] for k in ('table','bank'))
                        for r in rows))
out['functional'] = 'FAIL' if out['mismatch'] else 'PASS'
times = {}
for arm in ('reference','grouped','direct'):
    setup = (meta['setup_ns']+(meta['grouped_load_ns'] if arm=='grouped' else 0))/1e6
    data = [r[arm] for r in rows]
    ms = np.array([x['total_ns'] for x in data])/1e6
    total = ms+setup/len(rows)
    times[arm] = total
    timing = np.array([x['ns'] for x in data])/1e6
    accuracy = np.array([x['hits']/2**70 for x in data])
    out[arm] = dict(mean_ms=total.mean(),cold_ms=ms.mean()+setup,
        min_median_max_ms=np.quantile(total,[0,.5,1]).tolist(),
        stages_ms=timing.mean(0).tolist(),accuracy=accuracy.mean(),
        exact=sum(x['exact'] for x in data),setup_ms=setup,
        voting_ms=total[vote].mean(),voting_compile_ms=timing[vote,2].mean(),
        voting_accuracy=accuracy[vote].mean(),ambiguous_ms=total[extra].mean(),
        ambiguous_accuracy=accuracy[extra].mean(),
        mean_by_position=[total[[r['order'][j]==arm for r in rows]].mean() for j in range(3)])
    if arm=='reference':
        out['compiler_fraction'] = timing[:,2].mean()/total.mean()
g,b = times['grouped'],times['reference']
rng = np.random.default_rng(273)
draws = []
for _ in range(200):
    ix = rng.integers(512,size=(1000,3,512))+512*np.arange(3)[None,:,None]
    draws.append(g[ix].mean((1,2))/b[ix].mean((1,2)))
lo,hi = np.quantile(draws,[.0125,.9875])
out['ratio'] = dict(point=g.mean()/b.mean(),ci=[lo,hi],
    by_seed=(g.reshape(3,512).mean(1)/b.reshape(3,512).mean(1)).tolist(),
    decision='PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN')
print(json.dumps(out,indent=2))
