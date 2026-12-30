"""Descriptive R234 batch amortization and paired task transitions."""
import json
from pathlib import Path
import sys

import numpy as np

root = Path(sys.argv[1])
audit = json.load(open(root/'audit.json'))
rows = list(map(json.loads,(root/'scores.jsonl').open()))
assert len(rows)==768
cost = {}
start = 28301 if sys.argv[2:]==['--r282'] else 23201
durations = np.stack([np.load(root/f'{seed}.npz')['durations'] for seed in range(start,start+3)])
first = durations[:,0].sum()/768e9
selected = sum(audit[str(seed)]['fit_s'] for seed in range(start,start+3))/768
harden = np.mean([audit[str(seed)]['hard_us'] for seed in range(start,start+3)])/1e6
shared = audit['acquire_ms']/1000
for a,additional in dict(A=first,S=selected,H=selected+harden,D=0).items():
    accuracy,ns = np.array([r[a] for r in rows]).T
    cost[a] = dict(accuracy=accuracy.mean(),mean_us=ns.mean()/1000,added_s=additional,
                   shared_s=shared,seconds_by_batches={
                       n:shared+additional+n*ns.mean()/1e9 for n in (100,10000,1000000)})
    if a in 'HD':
        cost[a]['exact'] = sum(int(r[a+'_exact']) for r in rows)
for a,b in ('AS','SH','SD','HD'):
    diff = np.array([r[b][0]-r[a][0] for r in rows])
    cost[a+b] = dict(improved=int(sum(diff>0)),worse=int(sum(diff<0)),
                     equal=int(sum(diff==0)),net_words=int(diff.sum()*64))
with (root/'cost.json').open('x') as fh:
    print(json.dumps(cost,indent=2),file=fh)
