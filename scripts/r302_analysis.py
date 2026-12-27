"""Verify archived transcripts before paired visit and wall comparisons."""
import json
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
modes = 'NDP'
data = []
with open('results/r301/tasks.jsonl') as src,(root/'tasks.jsonl').open() as dst:
    for i,(a,b) in enumerate(zip(map(json.loads,src),map(json.loads,dst),strict=True)):
        assert a['key']==b['key']==(30001+i//128)*1000+i%128
        ref = next(s for s in a['samples'] if s['mode']=='T')
        seq = random.Random(a['key']).sample(modes,3)
        samples = b['samples']
        assert [s['mode'] for s in samples]==sum([seq[j:]+seq[:j] for j in range(3)],[])
        task = []
        for mode in modes:
            readings = []
            for s in samples:
                if s['mode']!=mode:
                    continue
                assert ref['extra']==s['extra'] and ref['table']==s['table']
                assert len(s['work'])==len(ref['extra'])
                assert 0<s['initial']<s['elapsed']
                for j,(cols,n) in enumerate(s['work']):
                    assert 1<=n<=1024
                    assert cols==511 if mode=='N' else cols==471-j if mode=='D' else 1<=cols<=471-j
                readings.append([sum(c*n for c,n in s['work']),s['elapsed']/1e6,
                                 (s['elapsed']-s['initial'])/1e6,sum(c for c,n in s['work'])])
            assert len({r[0] for r in readings})==1
            task.append(np.mean(readings,0))
        assert task[2][0]<=task[1][0]
        data.append(task)
x = np.array(data)
assert x.shape==(384,3,4)
report = dict(arms={},blocks=[])
for i,m in enumerate(modes):
    vals = x[:,i]
    report['arms'][m] = dict(visits=int(vals[:,0].sum()),columns=int(vals[:,3].sum()),
        build_ms=[vals[:,1].mean(),*np.quantile(vals[:,1],[0,.5,1])],
        post_ms=vals[:,2].mean())
for j in range(3):
    seed = 30001+j
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))+128*j
    sums = x[np.vstack((np.arange(128)+128*j,ix))].sum(1)
    ratios = sums[:,2]/sums[:,1]
    block = dict(seed=seed)
    for k,v in zip(('H02','H09','post','columns'),ratios.T):
        block[k] = [v[0],*np.quantile(v[1:],[.005,.995])]
    report['blocks'].append(block)
for k,target in [('H02',.75),('H09',.95)]:
    _,lo,hi = np.array([b[k] for b in report['blocks']]).T
    report[k] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(hi<=target)
                 else 'FAIL' if all(lo>target) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
