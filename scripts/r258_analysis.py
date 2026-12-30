"""Audit task pairing and summarize R258."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
ref = {r['key']:r['early'] for r in map(json.loads,open('results/r257/runs.jsonl'))}
checks = list(map(json.loads,open(root/'checks.jsonl')))
assert len(checks)==len(ref)==60 and {r['key'] for r in checks}==ref.keys()
for r in checks:
    for k,v in ref[r['key']].items():
        if not k.endswith('_ns'):
            assert r[k]==v
rows = list(map(json.loads,open(root/'runs.jsonl')))
assert len(rows)==240
data = {(r['key'],r['round']):r for r in rows}
for key in ref:
    assert [data[key,p]['first'] for p in range(4)] in ([1,0,1,0],[0,1,0,1])
ns = np.array([[data[key,p]['ns'] for key in ref] for p in range(4)])
assert ns.shape==(4,60,2) and ns.min()>0
means = ns.mean(axis=0)
draw = means[np.random.default_rng(258).integers(60,size=(10000,60))].mean(axis=1)
lo,hi = np.quantile(draw[:,0]/draw[:,1],[.025,.975])
a,b = means.mean(axis=0)
total = [sum(r[k] for k in ('pool_ns','ask_ns','final_ns')) for r in checks]
print(json.dumps(dict(mean_ms=[a/1e6,b/1e6],min_median_max_ms=np.quantile(
    ns/1e6,[0,.5,1],axis=(0,1)).tolist(),ratio=a/b,ci=[lo,hi],
    pass_ratios=(ns[:,:,0].mean(1)/ns[:,:,1].mean(1)).tolist(),
    accelerated_replay_mean_ms=np.mean(total)/1e6,
    decision='PASS' if lo>=2 else 'FAIL' if hi<2 else 'UNCERTAIN'),indent=2))
