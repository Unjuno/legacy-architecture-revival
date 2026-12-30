"""Check calibration samples, pairing and full vote paths."""
import gzip
import json
import math
from pathlib import Path
import sys
import numpy as np
from test_r350 import verify

root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
rates = dict(H=[.01]*7+[.09]*2,V=[.09]*7+[.01]*2,U=[.05]*9)
seen = set()
with gzip.open('results/r350/tasks.jsonl.gz','rt') as f:
    seen.update(tuple(r['gold'][0]) for r in map(json.loads,f))
with gzip.open(root/'tasks.jsonl.gz','rt') as f:
    for i,row in enumerate(map(json.loads,f)):
        j = i//256
        if i%256==0:
            u = np.random.default_rng(35111+j).random((512,9))
            for c,p in rates.items():
                fit = meta['fits'][j][c]
                counts = (u<p).sum(0).tolist()
                assert fit['counts']==counts
                prob = [min(.4,max(.002,(n+1)/514)) for n in counts]
                assert fit['weights']==[round(1000*math.log((1-x)/x)) for x in prob]
        t = tuple(row['H']['gold'][0])
        assert t not in seen
        seen.add(t)
        for c,p in rates.items():
            r = row[c]
            assert r['key']==(35101+j)*10000+i%256 and r['gold']==row['H']['gold']
            verify(r,dict(C=meta['fits'][j][c]['weights'],P=meta['old'][j]['weights']['C']),'LCP',p)
assert i==767
print('Verified 9 calibrations, 6912 paths and products, 884736 labels')
