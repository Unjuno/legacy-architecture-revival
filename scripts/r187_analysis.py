"""Separate preregistered transfer and lightweight-control gates."""
import json,sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
matched = sys.argv[2:]==['--r234']
certified = sys.argv[-1]=='--r282'
source = Path('results/r232') if matched else root
first,size,length = (28201,256,70) if certified else (23201,256,70) if matched else (18701,128,69)
rows = list(map(json.loads,(root/'scores.jsonl').open()))
assert len(rows)==3*size
acq = list(map(json.loads,(source/'acquired.jsonl').open()))
report = dict(acquire_ms=np.mean([x['total_ns'] for x in acq])/1e6)
limits = [1/120,119/120]
gates = dict(H=[],D=[])
for block,seed in enumerate(range(first,first+3)):
    batch = rows[size*block:size*(block+1)]
    assert [r['key'] for r in batch]==list(range(seed*1000,seed*1000+size))
    peaks = json.load(open(root/f'{seed}.peak'))
    fit = np.load(root/f'{seed}.npz')
    logs = list(map(json.loads,(root/f'{seed}.jsonl').open()))
    b = report[seed] = dict(fit_s=(fit['durations'].sum()+fit['select_ns'].item())/1e9,
                            hard_us=np.mean([r['hard_ns'] for r in logs])/1000)
    idx = np.random.default_rng(seed).integers(size,size=(10000,size))
    acc,times = {},{}
    for k in 'ASHD':
        acc[k],times[k] = np.array([r[k] for r in batch]).T
        mem = [v for arm,v in peaks if arm==k]
        assert len(mem)==3 and min(mem)>0
        b[k] = dict(accuracy=acc[k].mean(),ci=np.quantile(acc[k][idx].mean(1),limits).tolist(),
                    mean_us=times[k].mean()/1000,peak_KiB=np.median(mem),
                    us_range=np.quantile(times[k]/1000,[0,.5,1]).tolist(),
                    payload=11 if k in 'HD' else 220)
    for k in 'HD':
        ref = 'S' if k=='H' else 'D'
        b[k]['exact'] = sum(r[k+'_exact'] for r in batch)
        delta = acc[k]-acc['S']
        diff = np.quantile(delta[idx].mean(1),limits)
        ratio = np.quantile(times[k][idx].sum(1)/times['S'][idx].sum(1),limits)
        b[k].update(delta=delta.mean(),diff_ci=diff.tolist(),
                    ratio=times[k].mean()/times['S'].mean(),ratio_ci=ratio.tolist())
        checks = []
        for (lo,hi),threshold in [(b[ref]['ci'],.95),(diff,-.01),(-ratio[::-1],-.5)]:
            checks.append(1 if lo>=threshold and hi>lo else -1 if hi<threshold else 0)
        for f in ['peak_KiB','payload']:
            checks.append(1 if b[k][f]<=b['S'][f] else -1)
        gates[k].append(checks)
for k,h in [('H','H2'),('D','H3')]:
    g = np.array(gates[k])
    report[h] = dict(checks=gates[k],decision='PASS' if np.all(g==1) else
                     'FAIL' if np.any(np.all(g==-1,axis=0)) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
