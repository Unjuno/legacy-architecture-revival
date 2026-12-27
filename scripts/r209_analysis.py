"""Paired exact recovery and question agreement under three sources."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
assert len(scores)==len(runs)==384
arms = ('56','order','fresh')
for s,r in zip(scores,runs):
    assert s['key']==r['key']
    for a in arms:
        for b in arms:
            if r[a]['trace']==r[b]['trace']:
                assert r[a]['model']==r[b]['model'] and s[a]==s[b]


def report(rows,logs):
    out = {a:sum(s[a] for s in rows) for a in arms}
    for a,b in [('56','order'),('56','fresh'),('order','fresh')]:
        out[a+'_'+b] = dict(gains=sum(s[a]<s[b] for s in rows),
                            losses=sum(s[a]>s[b] for s in rows),
                            same_trace=sum(r[a]['trace']==r[b]['trace'] for r in logs),
                            same_model=sum(r[a]['model']==r[b]['model'] for r in logs))
    return out


blocks = []
for i in range(3):
    seed = 20901+i
    sl = slice(i*128,i*128+128)
    rows = scores[sl]
    assert [r['key'] for r in rows]==list(range(seed*1000,seed*1000+128))
    delta = [s['order']-s['56'] for s in rows]
    boot = np.random.default_rng(seed).choice(delta,(10000,128)).mean(1)
    blocks.append(dict(seed=seed,ci=np.quantile(boot,[.025,.975]).tolist(),**report(rows,runs[sl])))
decision = ('PASS' if all(.01<=b['ci'][0]<b['ci'][1] for b in blocks) else
            'FAIL' if all(b['ci'][1]<.01 for b in blocks) else 'UNCERTAIN')
times = {}
for a in arms:
    ns = [r['scan_ns']+r['48']['extend_ns']+r[a].get('prep_ns',0)+r[a]['extend_ns'] for r in runs]
    times[a] = dict(total=sum(ns),median=float(np.median(ns)),span=[min(ns),max(ns)])
summary = dict(decision=decision,overall=report(scores,runs),blocks=blocks,times_ns=times)
with (root/'summary.json').open('x') as out:
    json.dump(summary,out,indent=2)
print(decision,summary['overall'],times)
for b in blocks:
    print(b['seed'],b['56'],b['order'],b['fresh'],b['ci'])
