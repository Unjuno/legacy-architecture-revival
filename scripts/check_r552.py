"""Verify all R552 histograms using bitwise survivor masks."""
import json
import math
import statistics
from pathlib import Path
import sys
import numpy as np
from r551 import draw

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==1024
for i,r in enumerate(rows):
    assert (r['seed'],r['trial'])==(55201+i//256,i%256)
    chains,d,g,_,ranks = draw(r['seed'],r['trial'],1024)
    assert ranks.shape==(1024,24)
    preferred = ((g[None,:]>>np.arange(24)[:,None])&1)==(d[:,None]>0)
    masks = np.packbits(preferred,axis=1,bitorder='little').view('<u8').ravel()
    active = np.full(1024,2**64-1,dtype=np.uint64)
    for field in ranks.argsort(axis=1).T:
        reduced = active&masks[field]
        active = np.where(reduced!=0,reduced,active)
    assert np.all(active!=0) and not np.any(active&(active-1))
    for half,counts in zip(np.split(active,2),r['counts'],strict=True):
        assert len(half)==512
        hist = np.unpackbits(half.view('u1'),bitorder='little').reshape(512,64).sum(axis=0)
        assert hist.tolist()==counts
report = json.loads((root/'report.json').read_text())
for k in range(6):
    optimistic,feasible = [],[]
    for r in rows:
        a,b = r['counts']
        optimistic.append(sum(sorted((x+y for x,y in zip(a,b)),reverse=True)[:2**k])/1024)
        feasible.append(sum(b[i] for i in sorted(range(64),key=lambda i:-a[i])[:2**k])/512)
    for name,x in [('optimistic',optimistic),('feasible',feasible)]:
        m = statistics.mean(x)
        radius = math.sqrt(2*statistics.variance(x)*math.log(480)/1024)+7*math.log(480)/3069
        np.testing.assert_allclose(report['bounds'][k][name],[m-radius,m,m+radius],rtol=1e-12)
assert report['bounds'][4]['optimistic'][2]<.99 and report['primary']=='PASS'
print('Verified 1048576 winners and all 12 bounds')
