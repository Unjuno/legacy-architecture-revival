"""Estimate effects conditional on a four-way tie, without filling quotas."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
assert len(scores)==len(runs)==768
assert [s['key'] for s in scores]==[r['key'] for r in runs]
rows = [s for s in scores if s['ties']==4]
logs = [r for r in runs if r['ties']==4]


def report(group):
    counts = {a:sum(s[a] for s in group) for a in
              ('base','eligible','joint','fixed','adaptive','joint_expected',
               'fixed_expected','adaptive_expected')}
    return dict(n=len(group),gains=sum(s['adaptive']>s['joint'] for s in group),
                losses=sum(s['adaptive']<s['joint'] for s in group),**counts)


blocks = []
for seed in range(21901,21904):
    group = [s for s in rows if s['key']//1000==seed]
    assert group
    delta = [s['adaptive']-s['joint'] for s in group]
    boot = np.random.default_rng(seed).choice(delta,(10000,len(group))).mean(1)
    blocks.append(dict(seed=seed,ci=np.quantile(boot,[.025,.975]).tolist(),**report(group)))
decision = ('PASS' if all(.01<=b['ci'][0]<b['ci'][1] for b in blocks) else
            'FAIL' if all(b['ci'][1]<.01 for b in blocks) else 'UNCERTAIN')
times = {}
for a in ('joint','fixed','adaptive'):
    ns = [r['scan_ns']+r[a]['ns']+(0 if a=='joint' else
          r['base_ns']+r['target']['ns']+r['prepare_ns']) for r in logs]
    times[a] = dict(total=sum(ns),median=float(np.median(ns)),span=[min(ns),max(ns)])
summary = dict(decision=decision,overall=report(rows),blocks=blocks,times_ns=times,
               scan_all_ns=sum(r['scan_ns'] for r in runs),
               strata=[report([s for s in rows if s['balanced']==i]) for i in range(4)])
with (root/'summary.json').open('x') as out:
    json.dump(summary,out,indent=2)
print(decision,summary['overall'],times,summary['scan_all_ns'])
for b in blocks:
    print(b['seed'],b['n'],b['joint'],b['adaptive'],b['ci'])
for b in summary['strata']:
    print(b['n'],b['eligible'],b['joint'],b['adaptive'])
