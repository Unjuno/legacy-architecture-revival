"""Post hoc training collisions and paired outcome summaries by frozen panel."""
import sys
import json
import random
from pathlib import Path
from collections import Counter
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
train = json.loads(Path('results/r144/meta.json').read_text())['train']
report = {}
for seed in range(15701,15704):
    rows = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    block = report[seed] = {}
    for arm in ['selected']+[str(j) for j in range(8)]:
        qs = [q for q,_ in rows[0][arm]['trace'][:12]]
        assert all([q for q,_ in r[arm]['trace'][:12]]==qs for r in rows)
        counts = Counter(tuple(m.accepts(*cat[idx][:2],m.WORDS[q]) for q in qs) for idx in train)
        collision = sum(v*(v-1)//2 for v in counts.values())
        if arm=='selected':
            ref = json.loads(Path('results/r152/panels.json').read_text())
            assert collision==len(train)*(len(train)-1)//2-sum(ref['scores'][:12])
        block[arm] = dict(words=qs,distinct=len(counts),pairs=collision,
                          exact=sum(r[arm]['exact'] for r in rows))
    delta = np.array([[int(r['selected']['exact'])-int(r[str(j)]['exact'])
                       for j in range(8)] for r in rows])
    rng = np.random.default_rng(seed)
    ix = rng.integers(256,size=(10000,256))
    panels = rng.integers(8,size=(10000,8))
    # Direct Cartesian resampling for an independent implementation check.
    samples = np.concatenate([delta[t[:,:,None],p[:,None,:]].mean((1,2))
                              for t,p in zip(np.split(ix,100),np.split(panels,100))])
    block['contrast'] = [delta.mean(),*np.quantile(samples,[.025,.975])]
print(json.dumps(report,indent=2))
