"""Separate retention, adaptive questions and weighting effects."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
audit = list(map(json.loads,(root/'oracle.jsonl').read_text().splitlines()))
assert len(rows)==len(audit)==384
assert all(r['key']==s['key'] for r,s in zip(rows,audit))
report = dict(blocks=[],pools={})
outcomes = {}
for p in 'EL':
    size,exact,best = np.array([s[p] for s in audit]).T
    info = dict(mean_size=size.mean(),max_size=int(size.max()),ceiling_exact=int(exact.sum()),
                ceiling_accuracy=best.mean()/128,extract_ms=np.mean([r[p]['extract'] for r in rows])/1e6)
    for mode in 'DFMW':
        summary = {}
        for n in (1,4,8):
            items = [r[p][mode]['steps'][n-1] for r in rows]
            ok = np.array([int(x['exact']) for x in items])
            outcomes[p+mode,n] = ok
            diff = ok-outcomes[p+'D',n]
            times = np.array([r[p][mode]['setup']+sum(s[k] for s in r[p][mode]['steps'][:n]
                              for k in ('ask','oracle','update')) for r in rows])/1e6
            summary[n] = dict(exact=int(ok.sum()),accuracy=np.mean([x['correct'] for x in items])/128,
                              gained_lost_same=[int(sum(diff==k)) for k in (1,-1,0)],
                              query_ms=[times.mean(),*np.quantile(times,[0,.5,1])])
        info[mode] = summary
    report['pools'][p] = info

tests = dict(H06=('LM','LD'),H02=('LW','LM'),H10=('LW','EW'))
for j in range(3):
    seed = 29401+j
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    block = dict(seed=seed)
    for h,(a,b) in tests.items():
        d = (outcomes[a,8]-outcomes[b,8])[128*j:128*j+128]
        block[h] = dict(pp=[100*d.mean(),*np.quantile(100*d[ix].mean(1),[.005,.995])],
                        changes=[int(sum(d==k)) for k in (1,-1,0)])
    report['blocks'].append(block)
for h in tests:
    _,lo,hi = np.array([b[h]['pp'] for b in report['blocks']]).T
    report[h] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(lo>=5)
                 else 'FAIL' if all(hi<5) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
