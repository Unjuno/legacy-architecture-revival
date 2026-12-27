"""Cross final question source (first letter) with decoder shortlist (second)."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
f, r = root/'frozen', root/'fresh'
assert (f/'tasks.jsonl').read_bytes()==(r/'tasks.jsonl').read_bytes()


def read(folder, name):
    return map(json.loads,(folder/(name+'.jsonl')).read_text().splitlines())


def duration(log):
    return log['scan_ns']+log['48']['extend_ns']+log['56']['extend_ns']


rows = []
for a,b,x,y in zip(read(f,'scores'),read(r,'scores'),read(f,'runs'),read(r,'runs'),strict=True):
    assert a['key']==b['key']==x['key']==y['key']
    assert x['digest']==y['digest']
    for field in ('trace','model','loss','selected'):
        assert x['48'][field]==y['48'][field]
    assert a['included']==b['included'] and a['admitted']==b['admitted']
    changed = sum(u[0]!=v[0] for u,v in zip(x['56']['trace'],y['56']['trace'],strict=True))
    if not changed:
        assert a['56']==b['cross'] and a['cross']==b['56']
    scan = y['48']['refresh_ns']
    rows.append(dict(key=a['key'],FF=a['56'],FR=a['cross'],RF=b['cross'],RR=b['56'],
                     changed=changed,initial=a['included'],updated=a['admitted'],
                     frozen_ns=duration(x),fresh_ns=duration(y)+scan,scan_ns=scan,
                     tie_diagnostic_ns=y['48']['tie_ns']))
assert len(rows)==384


def report(group):
    result = {k:sum(r[k] for r in group) for k in ('FF','FR','RF','RR','initial','updated')}
    result['different'] = sum(bool(r['changed']) for r in group)
    for old,new in [('FF','FR'),('FF','RF'),('FR','RR'),('RF','RR'),('FF','RR')]:
        result[old+'_'+new] = [sum(r[new]>r[old] for r in group),sum(r[new]<r[old] for r in group)]
    return result


blocks = []
for i in range(3):
    seed = 20801+i
    batch = rows[128*i:128*(i+1)]
    assert [r['key'] for r in batch]==list(range(seed*1000,seed*1000+128))
    gains = [r['RR']-r['FR'] for r in batch]
    boot = np.random.default_rng(seed).choice(gains,(10000,128)).mean(1)
    blocks.append(dict(seed=seed,ci=np.quantile(boot,[.025,.975]).tolist(),**report(batch)))
decision = ('PASS' if all(.01<=b['ci'][0]<b['ci'][1] for b in blocks) else
            'FAIL' if all(b['ci'][1]<.01 for b in blocks) else 'UNCERTAIN')
times = {}
for k in ('frozen_ns','fresh_ns','scan_ns','tie_diagnostic_ns'):
    ns = [r[k] for r in rows]
    times[k] = dict(total=sum(ns),median=float(np.median(ns)),span=[min(ns),max(ns)])
result = dict(decision=decision,overall=report(rows),blocks=blocks,times=times)
with (root/'pairs.jsonl').open('x') as out:
    for row in rows:
        print(json.dumps(row),file=out)
with (root/'summary.json').open('x') as out:
    json.dump(result,out,indent=2)
print(result)
