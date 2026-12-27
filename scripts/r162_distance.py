"""Post hoc minimum transition edits after renaming, with unrestricted mask."""
import sys
import json
from itertools import permutations
from pathlib import Path
from collections import Counter

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def distance(t,u):
    # p maps predicted states to target states, preserving the start.
    return min(sum(p[t[2*i+s]]!=u[2*p[i]+s] for i in range(4) for s in (0,1))
               for p in ((0,)+a for a in permutations((1,2,3))))


root = Path(sys.argv[1])
cat = m.build_catalog()
train = json.loads((root/'meta.json').read_text())['train']
prior = [max(range(4),key=Counter(cat[i][0][j] for i in train).__getitem__) for j in range(8)]
report = dict(prior=prior)
for seed in range(16201,16204):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    block = report[seed] = {}
    for arm in ('prior','B','D','A','E'):
        hist = [0]*9
        for r in rows:
            t = prior if arm=='prior' else r[arm]['machine'][0]
            u = cat[r['target']][0]
            d = distance(t,u)
            assert d==0 or arm=='prior' or not r[arm]['exact']
            assert (d==0)==any(m.equivalent((t,mask),cat[r['target']][:2]) for mask in range(16))
            hist[d] += 1
        block[arm] = hist
print(json.dumps(report,indent=2))
