"""Exact length-70 scoring with paired stratified task intervals."""
import json
from pathlib import Path
from statistics import NormalDist
import sys
import numpy as np
from r251_exact import count

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
rows = list(map(json.loads,(root/'runs.jsonl').open()))
assert [r['key'] for r in rows]==[s*10000+i for s in range(27701,27704) for i in range(512)]
n = len(rows)
shared = (meta['setup_ns']+meta['load_ns'])/n
summary = dict(ties=0,fit_ms=meta['fit_ns']/1e6)
for r in rows:
    loss = r['evidence']['loss']
    summary['ties'] += loss.count(min(loss))>1
    r['arms']['compiled'] = dict(table=r['table'],reachable=True,ns=sum(r['ns'][2:]))
    gold = bytes([*r['gold'][0],r['gold'][1]])
    for x in r['arms'].values():
        t = bytes.fromhex(x['table'])
        x['accuracy'] = count(t,gold,70)/2**70
        x['exact'] = t==gold
        x['ms'] = (shared+sum(r['ns'][:2])+x['ns'])/1e6


def decision(lo,hi,gate):
    if lo==hi:
        return 'UNCERTAIN'
    return 'PASS' if lo>=gate else 'FAIL' if hi<gate else 'UNCERTAIN'


alpha = .0167
for arm in rows[0]['arms']:
    xs = [r['arms'][arm] for r in rows]
    a = np.array([x['accuracy'] for x in xs])
    p = sum(x['reachable'] for x in xs)/n
    z = NormalDist().inv_cdf(1-alpha/2)
    mid = p+z*z/(2*n)
    d = z*np.sqrt((p*(1-p)+z*z/(4*n))/n)
    ci = [(mid+s*d)/(1+z*z/n) for s in (-1,1)]
    ms = np.array([x['ms'] for x in xs])
    summary[arm] = dict(accuracy=a.mean(),exact=sum(x['exact'] for x in xs),
                        reachable=p,wilson=ci,mean_ms=ms.mean(),
                        min_median_max_ms=np.quantile(ms,[0,.5,1]).tolist(),
                        readout_us=np.mean([x['ns'] for x in xs])/1000)
    if arm=='first':
        base = a
        continue
    diff = (a-base)*100
    rng = np.random.default_rng(277)
    draws = []
    for _ in range(20):
        ix = rng.integers(512,size=(1000,3,512))+512*np.arange(3)[None,:,None]
        draws.extend(diff[ix].mean((1,2)))
    lo,hi = np.quantile(draws,[alpha/2,1-alpha/2])
    summary[arm].update(delta_pp=diff.mean(),interval=[lo,hi],
                        better=int(sum(diff>0)),worse=int(sum(diff<0)),
                        seeds_pp=diff.reshape(3,512).mean(1).tolist())
    if arm=='generate':
        gates = [decision(lo,hi,-1),decision(*ci,.95)]
        summary['H08'] = 'FAIL' if 'FAIL' in gates else 'PASS' if gates==['PASS']*2 else 'UNCERTAIN'
    if arm=='assist':
        summary['H06'] = decision(lo,hi,.1)
print(json.dumps(summary,indent=2))
