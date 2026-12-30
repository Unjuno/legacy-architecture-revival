"""Replay via dense candidate arrays and recompute block contrasts."""
import sys
import json
from pathlib import Path
import numpy as np

sys.path.insert(0, 'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

cat = m.build_catalog()
table = m.outcome_table(cat)[2]
rows = list(map(json.loads, open(sys.argv[1])))
assert len(rows) == 1536
results = {}
for seed in (12201, 12202, 12203):
    block = [r for r in rows if r['seed'] == seed]
    assert len(block) == len(set(r['target'] for r in block)) == 512
    values = {}
    summary = {}
    for arm in ('random', 'balanced', 'pair'):
        for r in block:
            trace = r[arm]['trace']
            assert trace[:12] == r['random']['trace'][:12]
            assert len(set(q for q, y in trace)) == len(trace)
            ids = np.arange(len(cat))
            for i, (q, y) in enumerate(trace):
                if i >= 12:
                    assert len(ids) > 1
                    if arm == 'pair':
                        assert q == np.flatnonzero(table[ids[0]] != table[ids[1]])[0]
                    if arm == 'balanced':
                        assert q == np.abs(table[ids].mean(axis=0)*len(ids)*2-len(ids)).round().argmin()
                assert y == table[r['target'], q]
                ids = ids[table[ids, q] == y]
            assert ids.tolist() == [r['target']] == [r[arm]['chosen']]
        values[arm] = np.array([[r[arm]['us'], len(r[arm]['trace'])] for r in block])
        summary[arm] = values[arm].mean(axis=0).tolist()
    for a,b in [('balanced','random'), ('pair','random'), ('balanced','pair')]:
        delta = values[a]-values[b]
        cost = delta @ [1,100]
        boot = np.random.default_rng(seed).choice(cost,(10000,512)).mean(axis=1)
        t,n = delta.mean(axis=0)
        summary[a+'-'+b] = [cost.mean(), *np.quantile(boot,[.025,.975]), -t/n if n<0 else None]
    results[seed] = summary
print(json.dumps(results,indent=2))
