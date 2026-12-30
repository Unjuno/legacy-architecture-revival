"""Report stream medians and ranges. All costs in ns."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
train = json.loads(Path('results/r419/meta.json').read_text())['fits']
report = []
invalid = 0


def bounds(x):
    return [int(f(x)) for f in (min,np.median,max)]


for seed in range(44401,44404):
    fit = next(r for r in train if r['n']==80 and r['seed']==seed-2490)
    prior = sum(fit[k] for k in ('teacher_ns','fit_ns','pack_ns'))
    s = dict(seed=seed)
    with np.load(root/f'{seed}.npz') as f:
        common = 80000*f['opt'].sum()
        for a in 'PT':
            offline, live = [np.array([r[3:] for r in rows if r[0]==seed and r[2]==arm])
                             for arm in (a.lower(),a)]
            assert offline.shape==(5,2) and live.shape==(5,6)
            invalid += int(np.sum((live[:,5]<live[:,3])|(live[:,3]<=0)))
            build = offline[:,0]+(prior if a=='T' else 0)
            serve = live[:,0]+live[:,1]
            cpu = build+serve
            excess = 80000*f[a+'gap'].sum()
            s[a] = dict(build=bounds(build),serve=bounds(serve),cpu=bounds(cpu),
                        excess=excess,avoidable=np.median(cpu)+excess,
                        total=np.median(cpu)+excess+common,rss=bounds(live[:,3]),
                        dirty=bounds(live[:,4]),peak=bounds(live[:,5]))
    for k in ('avoidable','total'):
        s[k+'_saving'] = 1-s['P'][k]/s['T'][k]
    report.append(s)
wins = sum(s['avoidable_saving']>=.05 for s in report)
ram = sum(s['P']['peak'][1]<=s['T']['peak'][1] for s in report)
gate = ['FAIL','UNCERTAIN','UNCERTAIN','PASS']
with (root/'summary.json').open('x') as out:
    print(json.dumps(dict(streams=report,invalid_peak=invalid,cost=gate[wins],
                          memory='UNCERTAIN' if invalid else gate[ram]),indent=2),file=out)
