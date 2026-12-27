"""R188 simultaneous quality and deployment gates."""
import sys,json
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'scores.jsonl').open()))
logs = list(map(json.loads,(root/'acquired.jsonl').open()))
report = {k:np.mean([x[k] for x in logs])/1e6 for k in ('total_ns','teacher_ns','compile_ns')}
report = {k.replace('_ns','_ms'):v for k,v in report.items()}
for k in ('dominant','changed','disagreements','D_exact','C_exact'):
    report[k] = sum(r[k] for r in rows)
gates = []
first = logs[0]['key']//1000
size = {18801:128,19601:128,19701:256,19801:256}[first]
assert len(rows)==len(logs)==3*size
for block,seed in enumerate(range(first,first+3)):
    batch = rows[size*block:size*(block+1)]
    peaks = json.load(open(root/f'{seed}.peak'))
    ix = np.random.default_rng(seed).integers(size,size=(10000,size))
    b = report[seed] = {}
    acc,times = {},{}
    for arm in ('DTBC' if first==19801 else 'DTUC'):
        acc[arm],times[arm] = np.array([x[arm] for x in batch]).T
        mem = [v for a,v in peaks if a==arm]
        assert len(mem)==3 and min(mem)>0
        b[arm] = dict(accuracy=acc[arm].mean(),mean_us=times[arm].mean()/1000,
                      range_us=np.quantile(times[arm],[0,.5,1]).tolist(),
                      peak_KiB=np.median(mem),payload=306 if arm in 'TUB' else 11)
        b[arm]['range_us'] = [x/1000 for x in b[arm]['range_us']]
    if first==19801:
        relative = times['T'][ix].sum(1)/times['B'][ix].sum(1)
        b['word_over_batch'] = [times['T'].mean()/times['B'].mean(),
                                *np.quantile(relative,[.025,.975])]
    checks = []
    for k,values,cut in [('quality',acc['T'],.95),('gain',acc['T']-acc['D'],0),
                         ('transfer',acc['C']-acc['T'],-.01),('net',acc['C']-acc['D'],None)]:
        lo,hi = np.quantile(values[ix].mean(1),[.00625,.99375])
        b[k] = [values.mean(),lo,hi]
        if cut is not None:
            good = lo>cut if k=='gain' else lo>=cut
            bad = hi<=cut if k=='gain' else hi<cut
            checks.append(1 if good and hi>lo else -1 if bad else 0)
    lo,hi = np.quantile(times['C'][ix].sum(1)/times['T'][ix].sum(1),[.00625,.99375])
    b['ratio'] = [times['C'].mean()/times['T'].mean(),lo,hi]
    checks.append(1 if hi<=.5 and hi>lo else -1 if lo>.5 else 0)
    for field in ('peak_KiB','payload'):
        checks.append(1 if b['C'][field]<=b['T'][field] else -1)
    b['checks'] = checks
    gates.append(checks)
gates = np.array(gates)
report['decision'] = ('PASS' if np.all(gates==1) else
                      'FAIL' if np.any(np.all(gates==-1,axis=0)) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
