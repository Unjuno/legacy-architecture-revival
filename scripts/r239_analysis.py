"""Paired unresolved effects and expected equal-budget random allocation."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').open()))
hard = [r for r in rows if r['gate']]
assert len(rows)==768 and len(hard)==208


def summarize(group,targeted=False):
    out = {}
    for a in 'BRAW':
        logs = [r[a if r['gate'] or not targeted else 'B'] for r in group]
        out[a] = dict(accuracy={k:np.mean([l[k] for l in logs])/64 for k in 'DAC'},
                      exact=sum(l['C_exact'] for l in logs),
                      unresolved=sum(bytes.fromhex(l['bank'])[1]==0 for l in logs))
    for a,b in ('BA','RA','AW'):
        d = np.array([(r[b]['C']-r[a]['C']) if r['gate'] or not targeted else 0 for r in group])
        out[a+b] = dict(wins=int(sum(d>0)),losses=int(sum(d<0)),ties=int(sum(d==0)),words=int(d.sum()))
    return out


report = dict(hard=summarize(hard),targeted=summarize(rows,True),universal=summarize(rows))
bounds = []
expected = 0
for i,seed in enumerate(range(23701,23704)):
    block = rows[i*256:i*256+256]
    assert [r['key'] for r in block]==[seed*1000+j for j in range(256)]
    subset = [r for r in block if r['gate']]
    n = len(subset)
    d = np.array([r['A']['C']-r['R']['C'] for r in subset])/64
    ix = np.random.default_rng(seed).integers(n,size=(10000,n))
    ci = np.quantile(d[ix].mean(1),[.025,.975]).tolist()
    bounds.append(ci)
    random_acc = np.mean([r['B']['C']+n/256*(r['A']['C']-r['B']['C']) for r in block])/64
    expected += random_acc/3
    report[seed] = dict(n=n,delta=d.mean(),ci=ci,random_allocation=random_acc,
                        targeted=summarize(block,True)['A']['accuracy']['C'])
report['H06'] = ('PASS' if all(.01<=l<h for l,h in bounds) else
                 'FAIL' if all(h<.01 for l,h in bounds) else 'UNCERTAIN')
report['random_allocation'] = expected
report['hard_mean_ms'] = {a:{k:np.mean([r[a][k] for r in hard])/1e6
                               for k in ('select_ns','bank_ns','compile_ns')} for a in 'RAW'}
report['hard_mean_ms']['prep'] = np.mean([r['prep_ns'] for r in hard])/1e6
print(report)
with (root/'audit.json').open('x') as fh:
    print(json.dumps(report,indent=2),file=fh)
