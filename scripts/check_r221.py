"""Verify actual word outputs against every possible cut and analyze paired rounds."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
runs = list(map(json.loads,(root/'runs.jsonl').open()))
inputs = {r['key']:r['tables'] for r in runs if r['ties']==4}
inputs.update({r['key']:r['tables'] for r in map(json.loads,open('results/r220/inputs.jsonl'))})
opt = {r['mask']:r['adaptive'] for r in json.load(open('results/r219/cuts.json'))}
plans = list(map(json.loads,(root/'plans.jsonl').open()))
assert len(plans)==len(inputs) and {r['key'] for r in plans}==inputs.keys()


def accept(t,q):
    state = 0
    for b in bin(q+1)[3:]:
        state = t[2*state+int(b)]
    return t[10]>>state&1


for row in plans:
    tables = inputs[row['key']]
    mask = 0
    stop = 511
    for q in range(511):
        col = sum(accept(t,q)<<(3-i) for i,t in enumerate(tables))
        cut = min(col,15-col)
        if cut:
            mask |= 1<<(cut-1)
        if opt.get(mask)==4:
            stop = min(stop,q+1)
    row['stop'] = stop
    row['capacity'] = opt[mask]
    for name,code in row['codes'].items():
        a,b,c = [code>>j&511 for j in (0,9,18)]
        assert max(a,b,c)<(511 if name=='full' else stop)
        paths = set()
        for t in tables:
            bit = accept(t,a)
            paths.add((bit,accept(t,c if bit else b)))
        assert len(paths)==opt[mask]

times = list(map(json.loads,(root/'times.jsonl').open()))
blocks = []
for seed in (22101,22102,22103,21900):
    sample = [p for p in plans if p['seed']==seed]
    n = len(sample)
    rows = [r for r in times if r['seed']==seed and r['step']>=0]
    assert [r['step'] for r in rows]==list(range(21)) and all(r['n']==n for r in rows)
    ns = {k:np.array([r['ns'][k] for r in rows])/(128*n) for k in rows[0]['ns']}
    ix = np.random.default_rng(seed).integers(21,size=(10000,21))
    ratio = np.median(ns['full'][ix],1)/np.median(ns['early'][ix],1)
    blocks.append(dict(seed=seed,n=n,ci=np.quantile(ratio,[.025,.975]).tolist(),
        speed=np.median(ns['full'])/np.median(ns['early']),
        full_scan=sum(p['stop']==511 for p in sample),
        changed=sum(p['codes']['full']!=p['codes']['early'] for p in sample),
        ns={k:[float(x.min()),float(np.median(x)),float(x.max())] for k,x in ns.items()}))
decision = ('PASS' if all(r['ci'][0]>=2 for r in blocks[:3]) else
            'FAIL' if all(r['ci'][1]<2 for r in blocks[:3]) else 'UNCERTAIN')
result = dict(decision=decision,blocks=blocks,scan_ns=sum(r['scan_ns'] for r in runs),
              selected_scan_ns=sum(r['scan_ns'] for r in runs if r['ties']==4))
with (root/'summary.json').open('x') as out:
    json.dump(result,out,indent=2)
with (root/'audit.jsonl').open('x') as out:
    for p in plans:
        print(json.dumps(p),file=out)
print(result)
