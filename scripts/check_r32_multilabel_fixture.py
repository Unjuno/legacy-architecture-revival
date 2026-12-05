#!/usr/bin/env python3
"""Check R32 pair target semantics on a fixed synthetic fixture."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=json.loads((ROOT/'experiments/r32_fire/fixtures/multilabel_pair_fixture.json').read_text())
idx={x:i for i,x in enumerate(p['relation_labels'])};targets={}
for r in p['relations']:
 key=(r['head'],r['tail']);targets.setdefault(key,set()).add(idx[r['type']])
allpairs=[(h,t) for h in range(len(p['entities'])) for t in range(len(p['entities']))]
e=p['expected']
assert len(allpairs)==e['pair_count']
assert sorted(targets[(0,0)])==e['self_pair_labels']
assert sorted(targets[(0,1)])==e['forward_multilabel']
assert sorted(targets[(1,0)])==e['reverse_labels']
assert sorted(targets.get((2,2),set()))==e['empty_pair_labels']
print('PASS_R32_MULTILABEL_PAIR_FIXTURE')
