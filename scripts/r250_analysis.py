"""Standalone costs under a fixed acquisition trace and equal model reuse."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'inputs.jsonl').open()))
audit = json.loads((root/'summary.json').read_text())
assert len(rows)==768
report = {}
build = {}
scores = {}
for name,t,s,exact in [('narrow','j','w','narrow_exact'),('wide','J','c','compiled_exact')]:
    prep = np.array([r['shared_ns']+r[t+'_ns'] for r in rows])
    compile_ns = np.array([r[s+'_ns'] for r in rows])
    build[name] = prep+compile_ns
    scores[name] = np.array([sum(x==y for x,y in zip(bytes.fromhex(r['labels'][s]),
                        bytes.fromhex(r['truth']),strict=True))/64 for r in rows])
    assert scores[name].mean()==audit['accuracy'][s]
    us = audit['mean_us'][s]
    teacher_us = us*audit[name]['speed']
    saving = teacher_us-us
    adequate = scores[name].mean()>=max(.95,audit['accuracy'][t]-.01)
    rec = report[name] = dict(teacher_build_ms=prep.mean()/1e6,build_ms=build[name].mean()/1e6,
          build_range_median_ms=np.percentile(build[name]/1e6,[0,50,100]).tolist(),
          compile_ms=compile_ns.mean()/1e6,exact=sum(r[exact] for r in rows),
          correct=int(scores[name].sum()*64),saving_us=saving)
    if adequate:
        rec['recovery_batches'] = compile_ns.mean()/1000/saving if saving>0 else None
        rec['total_ms'] = {n:dict(teacher=prep.mean()/1e6+n*teacher_us/1000,
                                  student=build[name].mean()/1e6+n*us/1000)
                           for n in (100,10000,1000000)}

blocks = report['blocks'] = []
for i,seed in enumerate(range(24901,24904)):
    sl = slice(256*i,256*i+256)
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    a,b = build['narrow'][sl],build['wide'][sl]
    delta = scores['narrow'][sl]-scores['wide'][sl]
    ratio = a[ix].sum(1)/b[ix].sum(1)
    cuts = [.0125,.9875]
    blocks.append(dict(seed=seed,ratio=[a.sum()/b.sum(),*np.quantile(ratio,cuts)],
                       delta=[delta.mean(),*np.quantile(delta[ix].mean(1),cuts)]))
good = all(r['ratio'][1]<r['ratio'][2]<=.5 and -.001<=r['delta'][1]<r['delta'][2] for r in blocks)
bad = all(r['ratio'][1]>.5 for r in blocks) or all(r['delta'][2]<-.001 for r in blocks)
report['H09'] = 'PASS' if good else 'FAIL' if bad else 'UNCERTAIN'
with (root/'costs.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report['H09'])
