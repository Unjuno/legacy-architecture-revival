"""Post hoc input-free slot modes from training targets only."""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

root = Path(sys.argv[1])
cat = m.build_catalog()


def slots(machine):
    t,a = machine[:2]
    return list(t)+[(a>>k)&1 for k in range(4)]


train = np.array([slots(cat[i]) for i in json.loads((root/'meta.json').read_text())['train']])
mode = [int(np.bincount(col).argmax()) for col in train.T]
report = dict(mode=mode)
for seed in range(14701,14704):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    gold = np.array([slots(cat[r['target']]) for r in rows])
    block = report[seed] = {}
    for name in ('mode','B','D'):
        p = mode if name=='mode' else np.array([slots(r[name]['machine']) for r in rows])
        ok = p==gold
        block[name] = dict(mean=float(ok.mean()),transition=float(ok[:,:8].mean()),
                           acceptance=float(ok[:,8:].mean()),by_slot=ok.mean(0).tolist())
print(json.dumps(report,indent=2))
