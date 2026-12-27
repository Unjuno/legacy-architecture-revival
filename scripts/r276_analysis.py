"""Paired R276 total timing with setup amortization."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
meta = json.loads((root/'meta.json').read_text())
assert [r['key'] for r in rows]==[s*10000+i for s in range(27601,27604) for i in range(512)]
report = {}
times = {}
pairs = {}
for k in ('base','native'):
    setup = (meta['setup_ns']+(k=='native')*meta['load_ns'])/1e6
    arm = 'B' if k=='native' else 'A'
    raw = np.array([[t for a,t in zip(r['order'],r['ns']) if a==arm] for r in rows])/1e6
    pairs[k] = raw.sum(2)+setup/len(rows)
    ms = raw.mean(1)
    assert ms.shape==(1536,4) and ms.min()>=0
    total = ms.sum(1)+setup/len(rows)
    times[k] = total
    report[k] = dict(mean_ms=total.mean(),stages_ms=ms.mean(0).tolist(),
                     min_median_max_ms=np.quantile(total,[0,.5,1]).tolist(),
                     cold_ms=ms.sum(1).mean()+setup)
t,u = times['native'],times['base']
rng = np.random.default_rng(276)
draws = []
for _ in range(20):
    ix = rng.integers(512,size=(1000,3,512))+512*np.arange(3)[None,:,None]
    draws.append(t[ix].mean((1,2))/u[ix].mean((1,2)))
lo,hi = np.quantile(draws,[.0125,.9875])
report['ratio'] = dict(point=t.mean()/u.mean(),ci=[lo,hi],
    by_seed=(t.reshape(3,512).mean(1)/u.reshape(3,512).mean(1)).tolist(),
    by_order={a:pairs['native'][mask].mean()/pairs['base'][mask].mean()
              for a in ('AB','BA')
              for mask in [np.array([[r['order'][j:j+2]==a for j in (0,2)] for r in rows])]},
    decision='PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN')
report['voting_tasks'] = sum(len(r['bank'])>26 for r in rows)
print(json.dumps(report,indent=2))
