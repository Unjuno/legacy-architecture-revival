"""Audit training counts and estimate paired differences at equal calls."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
fit = json.loads((root/'fit.json').read_text())
ranks = json.loads(Path('results/r210/fit.json').read_text())['ranks']
ties = set()
for folder in ('r207','r208/frozen','r209'):
    for row in map(json.loads,(Path('results')/folder/'scores.jsonl').open()):
        if row['gap']==0:
            ties.add(str(row['key']))
assert sorted(ties)==sorted(fit['tied'])
for group in (0,1):
    values = [r for k,r in ranks.items() if (k in ties)==group and r is not None]
    assert fit['conditional'][group]==(1+np.bincount(values,minlength=16)).tolist()
assert len(ranks)==1152
assert fit['weights']==[1+list(ranks.values()).count(i) for i in range(16)]
for name in ('r207','r208/frozen','r209'):
    for row in map(json.loads,(Path('results')/name/'scores.jsonl').open()):
        rank = ranks[str(row['key'])]
        assert (rank==0)==bool(row['48'])
        if not row['included']:
            assert rank is None

scores,runs = [list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
               for name in ('scores','runs')]
assert len(scores)==len(runs)==384
arms = ('56','learned','fallback','rule','conditional')
for s,r in zip(scores,runs):
    assert s['key']==r['key'] and str(s['key']) not in ranks
    for a in arms:
        if r[a]['trace']==r['conditional']['trace']:
            assert r[a]['model']==r['conditional']['model']


def report(rows,logs):
    out = {a:sum(s[a] for s in rows) for a in arms}
    for a in arms[:-1]:
        out['vs_'+a] = dict(gains=sum(s[a]<s['conditional'] for s in rows),
                            losses=sum(s[a]>s['conditional'] for s in rows),
                            same_trace=sum(r[a]['trace']==r['conditional']['trace'] for r in logs),
                            same_model=sum(r[a]['model']==r['conditional']['model'] for r in logs))
    return out


blocks = []
for i in range(3):
    seed = 21101+i
    sl = slice(i*128,i*128+128)
    rows = scores[sl]
    assert [r['key'] for r in rows]==list(range(seed*1000,seed*1000+128))
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    ci = {}
    for a in arms[:2]:
        delta = np.array([s['conditional']-s[a] for s in rows])
        ci[a] = np.quantile(delta[ix].mean(1),[.0125,.9875]).tolist()
    blocks.append(dict(seed=seed,ci=ci,**report(rows,runs[sl])))
passed = all(.01<=lo<hi for b in blocks for lo,hi in b['ci'].values())
failed = any(all(b['ci'][a][1]<.01 for b in blocks) for a in arms[:2])
decision = 'PASS' if passed else 'FAIL' if failed else 'UNCERTAIN'
times = {}
for a in arms:
    ns = [r['scan_ns']+r['48']['extend_ns']+r[a]['extend_ns'] for r in runs]
    times[a] = dict(total=sum(ns),median=float(np.median(ns)),span=[min(ns),max(ns)],
                    last=sum(r[a]['extend_ns'] for r in runs))
summary = dict(decision=decision,overall=report(scores,runs),blocks=blocks,times_ns=times)
with (root/'summary.json').open('x') as out:
    json.dump(summary,out,indent=2)
print(decision,summary['overall'],times)
for b in blocks:
    print(b['seed'],*[b[a] for a in arms],b['ci'])

# Registered stratification by ambiguity before the intervention.
strata = {}
for s,r in zip(scores,runs):
    losses = r['48']['loss']
    label = 'tied' if losses.count(min(losses))>1 else 'unique'
    strata.setdefault(label,[]).append((s,r))
diagnostic = {k:dict(n=len(v),**report(*zip(*v))) for k,v in strata.items()}
with (root/'ambiguity.json').open('x') as out:
    json.dump(diagnostic,out,indent=2)
