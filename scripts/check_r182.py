"""Rebuild beams by filtering a complete canonical catalogue, audit exported models."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
from scipy.special import expit
from dfa_five import catalogue, m, agreement

root = Path(sys.argv[1])
rows = list(map(json.loads,open('results/r180/tasks.jsonl')))
logs = list(map(json.loads,(root/'runs.jsonl').open()))
old = list(map(json.loads,open('results/r181/scores.jsonl')))
assert len(rows)==len(logs)==len(old)==384
from prefix_replay import replay

report = {}
bounds = []
with (root/'scores.jsonl').open('x') as fh:
    for block,seed in enumerate(range(18201,18204)):
        a,b,c,d = np.load(f'results/r181/{seed-100}.npz').values()
        records = []
        for i in range(128):
            pos = 128*block+i
            r,log = rows[pos],logs[pos]
            assert log['key']==r['key']==old[pos]['key']
            x = np.zeros((1,511),np.float32)
            for q,y in r['trace']:
                x[0,q] = 2*y-1
            p = expit(np.maximum(x@a+c,0)@b+d)[0,:50].astype(float)
            cost = np.rint(-1000*np.log(p.clip(min=1e-7))).astype(int).reshape(10,5)
            rec = dict(key=r['key'],W=old[pos]['W'],previous=old[pos]['G'])
            for arm in 'CG':
                rec[arm] = replay(r,log[arm],cost if arm=='G' else cost*0)
            records.append(rec)
            print(json.dumps(rec),file=fh)
        stats = report[seed] = {}
        for arm in 'CG':
            stats[arm] = dict(included=sum(r[arm]['included'] for r in records),
                              exact=sum(r[arm]['exact'] for r in records),
                              accuracy=np.mean([r[arm]['accuracy'] for r in records]))
        delta = np.array([r['G']['exact']-r['C']['exact'] for r in records])
        ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,128)).mean(1),[.025,.975])
        stats.update(gain=delta.mean(),ci=ci.tolist(),wins=int(sum(delta>0)),losses=int(sum(delta<0)))
        bounds.append(ci)
report['decision'] = ('PASS' if all(l>=.03 for l,h in bounds) else
                      'FAIL' if all(h<.03 for l,h in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
