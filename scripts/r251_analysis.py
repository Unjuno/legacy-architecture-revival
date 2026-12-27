"""Conditional estimates retain tasks as the resampling unit."""
import json
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
same = json.loads((root/'meta.json').read_text())['identical_keys']
assert len(rows)==60 and len(same)==708
assert sorted(same+[r['key'] for r in rows])==[1000*s+i for s in range(24901,24904) for i in range(256)]
data = []
for r in rows:
    rng = random.Random(r['key']+910000000)
    expected = []
    for _ in range(16):
        seq = rng.sample('gjwd',4)
        for i in range(4):
            expected.extend(seq[i:]+seq[:i])
    assert expected==[k for k,v in r['samples']] and min(v for k,v in r['samples'])>0
    times = [np.mean([v for k,v in r['samples'] if k==a])/16 for a in 'gjwd']
    y = bytes.fromhex(r['truth'])
    assert len(y)==1024
    scores = [sum(i==j for i,j in zip(bytes.fromhex(r['labels'][k]),y,strict=True)) for k in 'jwd']
    assert scores[2]==r['candidate_correct'][0] and scores[1] in r['candidate_correct']
    data.append([r['key']//1000,*scores,*times,r['compile_ns'],max(r['candidate_correct'])])

x = np.array(data)
report = dict(blocks=[],correct=dict(zip('jwd',x[:,1:4].sum(0).tolist())),
              mean_ns=dict(zip('gjwd',x[:,4:8].mean(0).tolist())),
              oracle_correct=int(x[:,9].sum()),compile_ms=x[:,8].mean()/1e6,
              better=int((x[:,2]>x[:,1]).sum()),worse=int((x[:,2]<x[:,1]).sum()),
              numpy=np.__version__)
gates = []
teacher_ns = 0
for seed in range(24901,24904):
    v = x[x[:,0]==seed]
    n = len(v)
    ix = np.random.default_rng(seed).integers(n,size=(10000,n))
    draws = v[ix].mean(1)
    means = v.mean(0)
    teacher_ns += n*min(means[4:6])
    block = dict(seed=seed,n=n,fastest='gj'[means[4:6].argmin()])
    flags = []
    for name,fun,cut in [('quality',lambda z:z[...,1]/1024,.95),
                         ('gain',lambda z:(z[...,1]-z[...,3])/1024,0),
                         ('transfer',lambda z:(z[...,2]-z[...,1])/1024,-.01),
                         ('ratio',lambda z:z[...,6]/z[...,4:6].min(-1),.5)]:
        lo,hi = np.quantile(fun(draws),[.00625,.99375])
        block[name] = [float(fun(means)),lo,hi]
        good,bad = lo>=cut,hi<cut
        if name=='gain':
            good,bad = lo>cut,hi<=cut
        if name=='ratio':
            good,bad = hi<=cut,lo>cut
        flags.append(1 if good and lo<hi else -1 if bad else 0)
    gates.append(flags)
    block['checks'] = flags
    report['blocks'].append(block)
gates = np.array(gates)
report['H06'] = 'PASS' if np.all(gates==1) else 'FAIL' if np.any(np.all(gates==-1,axis=0)) else 'UNCERTAIN'
report['speed'] = teacher_ns/x[:,6].sum()
report['recovery_batches'] = None
if x[:,1].mean()>=.95*1024 and (x[:,2]-x[:,1]).mean()>=-.01*1024 and report['speed']>1:
    report['recovery_batches'] = x[:,8].sum()/(teacher_ns-x[:,6].sum())
with (root/'summary.json').open('x') as f:
    json.dump(report,f,indent=2)
print(json.dumps(report))
