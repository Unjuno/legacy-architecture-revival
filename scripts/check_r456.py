"""Audit split isolation, selected design, label equality and offline accounting."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

root,teacher = map(Path,sys.argv[1:])
prior = set()
audit = {}
for stage in ('dev','confirm'):
    folder = root/stage
    summary = json.loads((folder/'summary.json').read_text())
    if stage=='dev':
        selected = min('CDEL',key=lambda a:np.mean(summary['expected'][a]['values']))
    assert selected==summary['winner']
    rows = list(map(json.loads,(folder/'runs.jsonl').read_text().splitlines()))
    assert len(rows)==(72 if stage=='dev' else 96)
    assert set(r[2] for r in rows)==set('IBCDEL' if stage=='dev' else 'IB'+selected)
    with np.load(folder/'test.npz') as f:
        test = set(map(tuple,f['x']))
    assert len(test)==80000 and test.isdisjoint(prior)
    train = set()
    features,labels = [],[]
    for seed,_,a,*rest in rows:
        with np.load(folder/f'{seed}{a}.npz') as f:
            features.append(f['x'])
            labels.append(f['y'])
            train.update(map(tuple,f['x']))
    assert train.isdisjoint(test) and train.isdisjoint(prior)
    prior.update(train|test)
    raw = subprocess.check_output([teacher],input=np.vstack(features).tobytes())
    assert raw==np.vstack(labels).tobytes()
    audit[stage] = dict(fits=len(rows),teacher_calls=len(rows)*256,
                        unique_train=len(train),queries=len(test),
                        transform_ns=sum(r[6] for r in rows),
                        labeling_ns=sum(r[7] for r in rows),
                        fit_ns=sum(r[5] for r in rows))
audit['selected'] = selected
with (root/'audit.json').open('x') as f:
    print(json.dumps(audit,indent=2),file=f)
