"""Conditional exact-recovery contrasts with paired acquisition noise."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest

rows = list(map(json.loads,(Path(sys.argv[1])/'tasks.jsonl').read_text().splitlines()))
assert len(rows)==1152
out = {}
exact = {}
for a in ('NN','WN','NW','WW'):
    rec = [r['results'][a] for r in rows]
    exact[a] = np.array([s['reason']=='exact' for s in rec],int)
    change = exact[a]-exact['NN']
    out[a] = dict(counts=Counter(s['reason'] for s in rec),
                  accuracy=np.mean([s['correct']/128 for s in rec]),
                  gained=int(sum(change>0)),lost=int(sum(change<0)))
for a in 'NW':
    times = np.array([r['policies'][a]['ns'] for r in rows])/1e6
    out[a] = dict(mean_size=np.mean([r['sizes'][a] for r in rows]),mean_ms=times.mean(),
                  min_median_max_ms=np.quantile(times,[0,.5,1]).tolist())
delta = exact['WW']-exact['NN']
gain,excluded = [],[]
for i in range(0,1152,384):
    sample = delta[i:i+384]
    idx = np.random.default_rng(31501+i//384+316).integers(384,size=(10000,384))
    gain.append(np.quantile(sample[idx].mean(1),[.005,.995]).tolist())
    counts = Counter(r['results']['NN']['reason'] for r in rows[i:i+384])
    excluded.append(list(binomtest(counts['cap']+counts['tier'],384-counts['exact']).proportion_ci(.99)))

def decision(bounds,target):
    return ('PASS' if all(lo>target for lo,hi in bounds) else
            'FAIL' if all(hi<target for lo,hi in bounds) else 'UNCERTAIN')

out['H06'] = dict(mean=delta.mean(),ci99=gain,decision=decision(gain,.02))
out['H03'] = dict(ci99=excluded,decision=decision(excluded,.5))
# Distinguish missing from the shortlist from binding capacity.
from test_r310 import run
caps = Counter()
transitions = Counter()
with open('results/r315/tasks.jsonl') as f:
    for r,src in zip(rows,map(json.loads,f),strict=True):
        assert src['key']==r['key']
        start = r['results']['NN']['reason']
        transitions[start+' to '+r['results']['WW']['reason']] += 1
        if start=='cap':
            t,b = src['gold']
            mismatches = sum(run(t+[b],bin(q+1)[3:].translate(str.maketrans('01','ab')))!=y
                             for q,y in src['trace'])
            caps[mismatches-int(r['bank'][:2],16)] += 1
out['missing_shortlist_initial_gap'] = caps
out['transitions'] = transitions
print(json.dumps(out,indent=2))
