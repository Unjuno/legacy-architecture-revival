"""Evaluate paired outcomes with an exact matched-budget random expectation."""
import sys,json
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'scores.jsonl').open()))
logs = list(map(json.loads,(root/'runs.jsonl').open()))
assert len(rows)==len(logs)==384
report = dict(scan_ms=np.mean([r['scan_ns'] for r in logs])/1e6)
bounds = []
for n in (48,56):
    section = report[n] = {}
    for block,seed in enumerate(range(18901,18904)):
        sl = slice(128*block,128*(block+1))
        batch = rows[sl]
        d = np.array([r[str(n)]['D'] for r in batch])
        c = np.array([r[str(n)]['C'] for r in batch])
        a = np.array([r[str(n+8)]['D'] for r in batch])
        tie = np.array([r[str(n)]['ties']>1 for r in batch])
        missing = np.array([not r['included'] for r in batch])
        g = np.where(tie,a,d)
        ix = np.random.default_rng(seed).integers(128,size=(10000,128))
        draws = (g-d)[ix].mean(1)-tie[ix].mean(1)*(a-d)[ix].mean(1)
        ci = np.quantile(draws,[.025,.975]).tolist()
        if n==48:
            bounds.append(ci)
        random_exact = d.sum()+tie.mean()*(a-d).sum()
        section[seed] = dict(D=int(d.sum()),A=int(a.sum()),G=int(g.sum()),C=int(c.sum()),
            R=random_exact,gain=(g.sum()-random_exact)/128,ci=ci,ties=int(tie.sum()),
            gated_wins=int(sum(g>d)),gated_losses=int(sum(g<d)),
            missed_errors=int(sum(~tie & (d==0))),missed_absent=int(sum(~tie & missing)),
            missed_wins=int(sum(~tie & (a>d))),missed_losses=int(sum(~tie & (a<d))),
            gate_ms=np.mean([r[str(n)]['gate_ns'] for r in logs[sl]])/1e6,
            extension_ms=np.mean([r[str(n+8)]['extend_ns'] for r in logs[sl]])/1e6,
            gated_extension_ms=np.mean([r[str(n+8)]['extend_ns']*t for r,t in zip(logs[sl],tie)])/1e6,
            compilation_ms=np.mean([r[str(n)].get('compile_ns',0) for r in logs[sl]])/1e6)
report['decision'] = ('PASS' if all(l>=.03 for l,h in bounds) else
                      'FAIL' if all(h<.03 for l,h in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
