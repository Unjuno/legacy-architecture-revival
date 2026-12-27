"""Matched changes from question selection through compilation."""
import json
from pathlib import Path
import sys
import numpy as np


def read(arm):
    with (Path(sys.argv[1])/arm/'inputs.jsonl').open() as f:
        return list(map(json.loads,f))


def correct(row,k):
    return np.frombuffer(bytes.fromhex(row['labels'][k]),np.uint8)==np.frombuffer(
        bytes.fromhex(row['truth']),np.uint8)


b,x = read('B'),read('X')
assert len(b)==len(x)==2304
changed = []
report = {}
for r,s in zip(b,x):
    assert r['key']==s['key'] and r['truth']==s['truth']
    different = r['trace']!=s['trace']
    if not different:
        assert r['model']==s['model'] and r['final']==s['final']
    changed.append(different)
report['trace_changes'] = sum(changed)
for k in 'djc':
    before,after = [np.stack([correct(r,k) for r in rows]) for rows in (b,x)]
    delta = (after.mean(1)-before.mean(1))*100
    out = report[k] = dict(delta_pp=delta.mean(),by_seed_pp=delta.reshape(3,768).mean(1).tolist(),
        models_changed=sum(r['model'][k]!=s['model'][k] for r,s in zip(b,x)),
        better=int(sum(delta>0)),worse=int(sum(delta<0)),same=int(sum(delta==0)),
        fixed=int((after & ~before).sum()),broken=int((before & ~after).sum()))
    if k=='c':
        draws = []
        rng = np.random.default_rng(286)
        for _ in range(100):
            ix = rng.integers(768,size=(200,3,768))+768*np.arange(3)[None,:,None]
            draws.extend(delta[ix].mean((1,2)))
        lo,hi = np.quantile(draws,[.025,.975])
        out.update(ci=[lo,hi],H06='PASS' if lo>=.1 else 'FAIL' if hi<.1 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
