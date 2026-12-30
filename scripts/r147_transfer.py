"""Post hoc familiar-language transfer and development slot diagnostics."""
from pathlib import Path
import json
import random
import sys
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

root = Path(sys.argv[1])
train = json.loads((root/'meta.json').read_text())['train']
cat = m.build_catalog()


def panel(key):
    x = np.zeros((len(train),1022),np.float32)
    for i,idx in enumerate(train):
        rng = random.Random(key+i)
        for q in rng.sample(range(511),24):
            x[i,q] = 1
            x[i,q+511] = m.accepts(*cat[idx][:2],m.WORDS[q])^int(rng.random()<.05)
    return x


def scores(outputs,targets):
    matches = []
    for (t,a),idx in zip(outputs,targets,strict=True):
        u,b = cat[idx][:2]
        matches.append([v==w for v,w in zip(t,u)]+[not ((a^b)>>i & 1) for i in range(4)])
    return dict(slot=float(np.mean(matches)),identical=int(np.all(matches,axis=1).sum()))


panels = dict(original=panel(14400000),fresh=panel(14790000))
report = {}
for seed in range(14701,14704):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    for n,arm in [(1,'B'),(8,'D')]:
        key = f'{seed}-{n}'
        stats = report[key] = {}
        with np.load(root/f'{key}.npz',allow_pickle=False) as z:
            for name,x in panels.items():
                for j in range(3):
                    x = x@z[f'arr_{j}'] + z[f'arr_{j+3}']
                    if j<2:
                        x = np.maximum(x,0)
                stats[name] = scores(map(m.decode_prediction,x),train)
        stats['dev'] = scores([r[arm]['machine'] for r in rows],[r['target'] for r in rows])
print(json.dumps(report,indent=2))
