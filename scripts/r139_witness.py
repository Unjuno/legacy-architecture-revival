"""Post hoc diagnostic on the archived counterexample only."""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

row = json.loads((Path(sys.argv[1])/'known.json').read_text())
cat = m.build_catalog()
table = m.outcome_table(cat)[2]
q,y = np.array(row['trace'][:37]).T
loss = (table[:,q]!=y).sum(1)
order = loss.argsort(kind='stable')
leader,runner = map(int,order[:2])
gold = row['target']
probe,answer = row['trace'][37]
near = order[loss[order]==loss[runner]]
coverage = (table[near]!=table[leader]).sum(0)
best = int(coverage.argmax())
assert probe==np.flatnonzero(table[leader]!=table[runner])[0]
# Breadth-first unions give the minimum number of distinct probes under noiseless answers.
masks = {}
for word,col in zip(m.WORDS,(table[near]!=table[leader]).T):
    masks.setdefault(sum(1<<i for i in np.flatnonzero(col).tolist()),word)
paths = {0:[]}
full = (1<<len(near))-1
front = [0]
while full not in paths:
    nxt = []
    for seen in front:
        for mask,word in masks.items():
            if seen|mask not in paths:
                paths[seen|mask] = paths[seen]+[word]
                nxt.append(seen|mask)
    assert nxt
    front = nxt
print(json.dumps(dict(minimum_cover=paths[full],leader=leader,runner=runner,gold=gold,
    gold_rank=int(np.where(order==gold)[0][0])+1,
    losses=loss[[leader,runner,gold]].tolist(),nearest=len(near),
    probe=m.WORDS[probe],answers=table[[leader,runner,gold],probe].tolist(),
    observed=answer,covered=int(coverage[probe]),
    widest=m.WORDS[best],widest_covered=int(coverage[best]),
    widest_answers=table[[leader,runner,gold],best].tolist()),indent=2))
