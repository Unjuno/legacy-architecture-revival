"""Matched prefix effects and modeled serial delay at fixed per-arm setup."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==3072
setup = json.loads((root/'meta.json').read_text())['setup']
out = {}
exact,covered,times,answers = {},{},{},{}
for n in (40,36,32):
    arms = [r[str(n)] for r in rows]
    exact[n] = np.array([int(s['exact']) for s in arms])
    covered[n] = np.array([int(s['covered']) for s in arms])
    times[n] = np.array([(setup/1024+sum(s[k] for k in ('observe','scan','active','execute')))/1e6
                         for s in arms])
    answers[n] = np.array([n+len(s['steps'])+bool(s['extra']) for s in arms])
    delta = exact[n]-exact[40]
    result = dict(exact=int(exact[n].sum()),covered=int(covered[n].sum()),
                  shortlisted=sum(s['shortlisted'] for s in arms),
                  mean_bank=np.mean([s['size'] for s in arms]),
                  saturated=sum(s['size']==1024 for s in arms),
                  accuracy=np.mean([s['correct']/128 for s in arms]),
                  gained=int(sum(delta>0)),lost=int(sum(delta<0)),mean_ms=times[n].mean(),
                  min_median_max_ms=np.quantile(times[n],[0,.5,1]).tolist(),
                  answers=int(answers[n].sum()),unfunded=sum(s['tied'] and not s['extra'] for s in arms),
                  delayed_ms=np.mean(times[n]+answers[n]))
    for k in ('observe','scan','active','execute'):
        result[k+'_ms'] = np.mean([s[k] for s in arms])/1e6
    out[n] = result
coverage,gap,ratio = [],[],[]
for j in range(3):
    rng = np.random.default_rng(32201+j+323)
    c,g,t = [],[],[]
    for _ in range(100):
        idx = 1024*j+rng.integers(1024,size=(100,1024))
        c.extend((covered[36]-covered[40])[idx].mean(1))
        g.extend((exact[36]-exact[40])[idx].mean(1))
        t.extend((times[36]+answers[36])[idx].mean(1)/(times[40]+answers[40])[idx].mean(1))
    for dst,src in ((coverage,c),(gap,g),(ratio,t)):
        dst.append(np.quantile(src,[.005,.995]).tolist())
h3 = h9 = 'UNCERTAIN'
if all(lo!=hi for lo,hi in coverage):
    if all(lo>-.01 for lo,hi in coverage):
        h3 = 'PASS'
    elif all(hi<-.01 for lo,hi in coverage):
        h3 = 'FAIL'
if not any(out[n]['unfunded'] for n in out) and all(lo!=hi for lo,hi in gap+ratio):
    if all(lo>-.01 for lo,hi in gap) and all(hi<.95 for lo,hi in ratio):
        h9 = 'PASS'
    elif all(hi<-.01 for lo,hi in gap) or all(lo>.95 for lo,hi in ratio):
        h9 = 'FAIL'
out['H03'] = dict(coverage=coverage,decision=h3)
out['H09'] = dict(gap=gap,ratio=ratio,decision=h9)
print(json.dumps(out,indent=2))
