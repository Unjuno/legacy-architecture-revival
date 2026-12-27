"""Paired local times, modeled delay, exact recovery and reply accounting."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').read_text().splitlines()))
setup = json.loads((root/'meta.json').read_text())['setup']
assert len(rows)==3072
out = dict(tied=sum(r['tied'] for r in rows),
           unfunded=sum(r['tied'] and not r['arms']['T']['extra'] for r in rows),
           stopped=sum(len(r['C']['steps'])<8 for r in rows),
           balances=[r['credit'] for r in rows[1023::1024]])
exact,times,answers = {},{},{}
for a in 'NCTR':
    arms = [r['arms'][a] for r in rows]
    exact[a] = np.array([int(s['exact']) for s in arms])
    base = 'N' if a=='N' else 'C'
    answers[a] = np.array([40+len(r[base]['steps'])+bool(s['extra']) for r,s in zip(rows,arms)])
    times[a] = np.array([(setup/1024+r['observe']+r['scan']+r[base]['ns']+
                          (r['accounting'] if a in 'TR' else 0)+s['resolve']+s['execute'])/1e6
                         for r,s in zip(rows,arms)])
    delta = exact[a]-exact['N']
    out[a] = dict(exact=int(exact[a].sum()),accuracy=np.mean([s['correct']/128 for s in arms]),
                  gained=int(sum(delta>0)),lost=int(sum(delta<0)),mean_ms=times[a].mean(),
                  min_median_max_ms=np.quantile(times[a],[0,.5,1]).tolist(),
                  answers=int(answers[a].sum()),max_answers=int(max(answers[a])),
                  delayed_ms=np.mean(times[a]+answers[a]))
gain,ratio = [],[]
for j in range(3):
    rng = np.random.default_rng(32201+j+322)
    gains,ratios = [],[]
    for _ in range(100):
        idx = 1024*j+rng.integers(1024,size=(100,1024))
        gains.extend((exact['T']-exact['N'])[idx].mean(1))
        ratios.extend((times['T']+answers['T'])[idx].mean(1)/(times['N']+answers['N'])[idx].mean(1))
    gain.append(np.quantile(gains,[.005,.995]).tolist())
    ratio.append(np.quantile(ratios,[.005,.995]).tolist())
h6 = h9 = 'UNCERTAIN'
if not out['unfunded'] and all(lo!=hi for lo,hi in gain):
    if all(lo>.01 for lo,hi in gain):
        h6 = 'PASS'
    elif all(hi<.01 for lo,hi in gain):
        h6 = 'FAIL'
if not out['unfunded'] and all(lo!=hi for lo,hi in ratio):
    if all(hi<.95 for lo,hi in ratio):
        h9 = 'PASS'
    elif all(lo>.95 for lo,hi in ratio):
        h9 = 'FAIL'
out['H06'] = dict(gain=gain,decision=h6)
out['H09'] = dict(ratio=ratio,decision=h9)
print(json.dumps(out,indent=2))
