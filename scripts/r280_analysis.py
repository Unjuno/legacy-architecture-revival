"""Exact accuracy and paired resource gates for observation stopping."""
from pathlib import Path
from collections import Counter
import sys
import json
import numpy as np
from r251_exact import count

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
with (root/'runs.jsonl').open() as f:
    rows = list(map(json.loads,f))
assert [r['key'] for r in rows]==[s*10000+i for s in range(28001,28004) for i in range(512)]
setup = (meta['setup_ns']+meta['load_ns'])/len(rows)
report = {}
for gap in ('0','2','4'):
    arms = [r['arms'][gap] for r in rows]
    hits = [count(bytes.fromhex(x['table']),bytes([*r['gold'][0],r['gold'][1]]),70)
            for r,x in zip(rows,arms)]
    q = np.array([len(x['trace']) for x in arms])
    t = (np.array([x['ns'] for x in arms])+setup)/1e6
    out = report[gap] = dict(accuracy=sum(hits)/len(rows)/2**70,questions=q.mean(),
        mean_ms=t.mean(),min_median_max_ms=np.quantile(t,[0,.5,1]).tolist(),
        exits=Counter(str(x['exit_at']) for x in arms))
    if gap=='0':
        h0,q0,t0 = hits,q,t
        continue
    d = np.array([(x-y)*100/2**70 for x,y in zip(hits,h0)])
    saved = q0-q
    out.update(better=int(sum(d>0)),worse=int(sum(d<0)),delta_pp=d.mean(),
               saved=saved.mean(),ratio=t.mean()/t0.mean(),
               seeds_pp=d.reshape(3,512).mean(1).tolist())
    rng = np.random.default_rng(280)
    samples = []
    for _ in range(20):
        ix = rng.integers(512,size=(1000,3,512))+512*np.arange(3)[None,:,None]
        a,b,c,f = [x[ix].mean((1,2)) for x in (d,saved,t,t0)]
        samples.append(np.stack((a,b,c/f),axis=1))
    lo,hi = np.quantile(np.vstack(samples),[.00835,.99165],axis=0)
    out['ci_delta_saved_ratio'] = [lo.tolist(),hi.tolist()]
    if gap=='2':
        out['decision'] = ('PASS' if lo[0]>=-.1 and lo[1]>=2 and hi[2]<=.9 else
                           'FAIL' if hi[0]<-.1 or hi[1]<2 or lo[2]>.9 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
