"""Partition R274 wall time and bootstrap shares on paired tasks."""
import json
import sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert [r['key'] for r in rows]==[s*10000+i for s in range(27301,27304) for i in range(512)]
setup = json.loads((root/'meta.json').read_text())['setup_ns']/len(rows)
for r in rows:
    assert sum(r['parts'].values())==r['instrumented'][0]
    assert (r['reason']=='rescan')==(r['parts']['rescan']>0)
    assert 48<=r['length']<=52
plain = np.array([sum(r['plain'])+setup for r in rows])
timed = np.array([sum(r['instrumented'])+setup for r in rows])
parts = {k:np.array([r['parts'][k] for r in rows]) for k in rows[0]['parts']}
for j,k in enumerate(('extra','compile','validate'),1):
    parts[k] = np.array([r['instrumented'][j] for r in rows])
parts['setup'] = np.full(len(rows),setup)
assert np.allclose(sum(parts.values()),timed,rtol=0,atol=.001)
ratio = timed.mean()/plain.mean()
out = dict(plain_ms=plain.mean()/1e6,instrumented_ms=timed.mean()/1e6,
           ratio=ratio,rescans=int(sum(parts['rescan']>0)),stages={})
for k,a in parts.items():
    out['stages'][k] = dict(mean_ms=a.mean()/1e6,share=a.mean()/timed.mean(),
        min_median_max_ms=(np.quantile(a,[0,.5,1])/1e6).tolist())
rng = np.random.default_rng(274)
draws = []
for _ in range(20):
    ix = rng.integers(512,size=(1000,3,512))+512*np.arange(3)[None,:,None]
    draws.append(parts['scan'][ix].mean((1,2))/timed[ix].mean((1,2)))
lo,hi = np.quantile(draws,[.025,.975])
out['scan_ci'] = [lo,hi]
out['decision'] = 'UNCERTAIN' if abs(ratio-1)>.1 else (
    'PASS' if lo>=.25 else 'FAIL' if hi<.25 else 'UNCERTAIN')
out['scan_by_seed'] = (parts['scan'].reshape(3,512).mean(1)/timed.reshape(3,512).mean(1)).tolist()
out['ask_by_count'] = {}
for n in range(5):
    a = parts['ask'][[r['length']==48+n for r in rows]]
    if len(a):
        out['ask_by_count'][n] = dict(tasks=len(a),mean_ms=a.mean()/1e6)
print(json.dumps(out,indent=2))
