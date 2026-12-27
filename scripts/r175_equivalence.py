"""Post hoc full-language equivalence and sampled false reassurance."""
import json
import sys
from pathlib import Path
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m
cat = m.build_catalog()
report = {}
for seed in range(17501,17504):
    rows = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    result = report[seed] = {}
    for arm in ('D','H'):
        exact = missed = 0
        for r in rows:
            gold = cat[r['target']][:2]
            machine = cat[r['chosen']][:2] if arm=='D' else (r['hard'][:8],r['hard'][8])
            if m.equivalent(machine,gold):
                exact += 1
            elif all(m.accepts(*gold,w)==m.accepts(*machine,w) for w in m.WORDS):
                raise AssertionError('No witness through length eight')
            else:
                import random
                rng = random.Random(r['key']+500000000)
                missed += int(r['outputs'][arm]==[m.accepts(*gold,rng.choices('ab',k=67)) for _ in range(64)])
        result[arm] = dict(exact=exact,wrong_but_sample_perfect=missed)
print(json.dumps(report,indent=2))
