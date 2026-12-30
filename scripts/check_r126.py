"""Recompute paired contrasts from raw timings and R124 outcomes."""
import json
import sys
from pathlib import Path
import numpy as np

root = Path(sys.argv[1])
summary = json.loads((root/'summary.json').read_text())
verdicts = {}
for arm in ('eight','hybrid'):
    passes, fails = [], []
    for seed in (12401,12402,12403):
        ref = list(map(json.loads,open(f'results/r124/{seed}.jsonl')))
        rows = list(map(json.loads,open(root/f'{seed}.jsonl')))
        assert len(rows)==len(ref)==256
        assert [r['key'] for r in ref]==[r['key'] for r in rows]
        def elapsed(a):
            raw = np.array([r['ns'][a] for r in rows])
            assert raw.shape==(256,3) and raw.min()>0
            return np.sort(raw,axis=1)[:,1]
        speed = elapsed('teacher')/elapsed(arm)
        delta = np.array([int(x[arm][0]==x['target'])-int(x['teacher'][0]==x['target']) for x in ref])
        rng = np.random.default_rng(seed)
        indices = rng.choice(256,(10000,256))
        for key,v,threshold,fn in [('accuracy',delta,-.01,np.mean),('speed',speed,2,np.median)]:
            lo,hi = np.percentile(fn(v[indices],axis=1),[2.5,97.5])
            assert np.allclose(summary['blocks'][str(seed)][arm][key],[fn(v),lo,hi])
            passes.append(lo>=threshold)
            fails.append(hi<threshold)
        print(seed,arm,summary['blocks'][str(seed)][arm])
    verdicts[arm] = 'PASS' if all(passes) else 'FAIL' if any(fails) else 'UNCERTAIN'
print(verdicts)
