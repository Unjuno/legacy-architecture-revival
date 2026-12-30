"""Validate artifacts, report paired changes and bootstrap task gains."""
from pathlib import Path
import json
import sys

import numpy as np


def read(path):
    with path.open() as f:
        return list(map(json.loads,f))


root = Path(sys.argv[1])
rows = read(root/'runs.jsonl')
refs = read(Path('results/r246/runs.jsonl'))
targets = read(Path('results/r245/runs.jsonl'))
assert [r['key'] for r in rows]==[s*1000+i for s in range(24201,24204) for i in range(256)]
report = {}
for cap in ('16','1024'):
    changed = fixed = broken = new = 0
    gains = []
    for r,b,t in zip(rows,refs,targets,strict=True):
        assert r['key']==b['key']==t['key']
        a,h = r[cap],b[cap]
        assert a['exact']==(r['rank']==a['index']+1)
        assert 0<=a['index']<int(cap)
        if a['cost'] is not None:
            old,fresh,den = a['cost']
            assert 0<=fresh<=old<=den
        else:
            assert r['majority'] and a['index']==h['index']==0
        labels,base,y = [bytes.fromhex(v) for v in (a['labels'],h['labels'],t['truth'])]
        assert len(labels)==len(base)==len(y)==64
        assert sum(x==z for x,z in zip(labels,y))==a['correct']
        fixed += sum(x==z!=w for x,z,w in zip(labels,y,base))
        broken += sum(w==z!=x for x,z,w in zip(labels,y,base))
        changed += a['index']!=h['index']
        new += a['exact'] and a['index']>=16
        gains.append(a['correct']-h['correct'])
    assert sum(gains)==fixed-broken
    report[cap] = dict(changed=changed,fixed=fixed,broken=broken,new_exact=new,
                       improved=sum(v>0 for v in gains),worse=sum(v<0 for v in gains),
                       exact=sum(r[cap]['exact'] for r in rows),
                       correct=sum(r[cap]['correct'] for r in rows))
blocks = report['blocks'] = []
for i,seed in enumerate(range(24201,24204)):
    delta = np.array(gains[256*i:256*i+256])/64
    draws = np.random.default_rng(seed).choice(delta,(10000,256)).mean(1)
    blocks.append(dict(seed=seed,delta=float(delta.mean()),ci=np.quantile(draws,[.025,.975]).tolist()))
bounds = [b['ci'] for b in blocks]
report['H06'] = ('PASS' if all(.001<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.001 for l,h in bounds) else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(json.dumps(report))
