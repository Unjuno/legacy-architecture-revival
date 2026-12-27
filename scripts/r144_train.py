"""Post hoc training reconstruction and slot diagnostics, no further fitting."""
import json
import sys
import random
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

root = Path(sys.argv[1])
cat = m.build_catalog()
train = json.loads((root/'meta.json').read_text())['train']
X = np.zeros((len(train),1022),np.float32)
for i,idx in enumerate(train):
    rng = random.Random(14400000+i)
    for q in rng.sample(range(511),24):
        X[i,q] = 1
        X[i,q+511] = m.accepts(*cat[idx][:2],m.WORDS[q]) ^ int(rng.random()<.05)


def summarize(pred,indices):
    correct = []
    for (t,a),idx in zip(pred,indices,strict=True):
        u,b = cat[idx][:2]
        correct.append([x==y for x,y in zip(t,u)]+[not ((a^b)>>i & 1) for i in range(4)])
    return dict(n=len(correct),exact_slots=int(np.all(correct,axis=1).sum()),
                mean_slot_accuracy=float(np.mean(correct)),by_slot=np.mean(correct,axis=0).tolist())


report = {}
for seed in range(14401,14404):
    z = np.load(root/f'{seed}.npz',allow_pickle=False)
    x = X
    for j in range(3):
        x = x @ z[f'arr_{j}'] + z[f'arr_{j+3}']
        if j<2:
            x = np.maximum(x,0)
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    report[seed] = dict(train=summarize(map(m.decode_prediction,x),train),
                        dev=summarize([r['B']['machine'] for r in rows],[r['target'] for r in rows]))
print(json.dumps(report,indent=2))
