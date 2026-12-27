"""Per-budget R232 gates with aligned task resampling."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'scores.jsonl').open()))
raw = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==len(raw)==768
assert all(r['key']==s['key'] for r,s in zip(rows,raw))
report = dict(shared_acquisition_ms=np.mean([r['acquire_ns'] for r in raw])/1e6)
decisions = []
for n in map(str,[*range(40,49),56]):
    group = [r[n] for r in rows]
    summary = report[n] = {k:sum(r[k] for r in group) for k in ('majority','changed','D_exact','C_exact')}
    for k in ('bank_ns','compile_ns'):
        summary[k] = np.mean([r[n][k] for r in raw])
    gates = []
    for a in 'DAC':
        acc,ns = np.array([r[a] for r in group]).T
        summary[a] = dict(accuracy=acc.mean(),us=ns.mean()/1000,range_us=np.percentile(ns/1000,[0,50,100]).tolist())
    for i,seed in enumerate(range(23201,23204)):
        block = summary[seed] = {}
        peak = json.load(open(root/f'{seed}.peak'))
        batch = group[256*i:256*(i+1)]
        ix = np.random.default_rng(seed).integers(256,size=(10000,256))
        acc,ns,mem = {},{},{}
        for a in 'DAC':
            acc[a],ns[a] = np.array([r[a] for r in batch]).T
            values = [v for k,arm,v in peak if k==int(n) and arm==a]
            assert len(values)==3 and min(values)>0
            mem[a] = float(np.median(values))
        block['peak_KiB'] = mem
        flags = []
        for label,v,cut in [('quality',acc['A'],.95),('gain',acc['A']-acc['D'],0),
                             ('transfer',acc['C']-acc['A'],-.01)]:
            lo,hi = np.quantile(v[ix].mean(1),[.00625,.99375])
            block[label] = [v.mean(),lo,hi]
            good = lo>cut if label=='gain' else lo>=cut
            bad = hi<=cut if label=='gain' else hi<cut
            flags.append(1 if good and hi>lo else -1 if bad else 0)
        lo,hi = np.quantile(ns['C'][ix].sum(1)/ns['A'][ix].sum(1),[.00625,.99375])
        block['ratio'] = [ns['C'].sum()/ns['A'].sum(),lo,hi]
        flags.extend([1 if lo<hi<=.5 else -1 if lo>.5 else 0,1 if mem['C']<=mem['A'] else -1,1])
        gates.append(flags)
        block['checks'] = flags
    gates = np.array(gates)
    decision = 'PASS' if np.all(gates==1) else 'FAIL' if np.any(np.all(gates==-1,axis=0)) else 'UNCERTAIN'
    summary['decision'] = decision
    decisions.append(decision)
    speed = summary['A']['us']/summary['C']['us']
    summary['point_joint'] = bool(summary['A']['accuracy']>=.95 and speed>=2)
    print(n,summary['majority'],*[round(summary[a]['accuracy']*100,3) for a in 'DAC'],
          round(speed,3),summary['D_exact'],summary['C_exact'],decision,gates[:,3].tolist())
report['sweep'] = 'FAIL' if set(decisions)=={'FAIL'} else 'UNCERTAIN'
with (root/'audit.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
