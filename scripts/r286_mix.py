"""Post hoc vote prevalence substitution at fixed pooled group costs."""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1])
masks = []
times = []
for arm in 'BX':
    folder = root/arm
    with (folder/'inputs.jsonl').open() as f:
        rows = list(map(json.loads,f))
    masks.append([len(r['model']['j'])>26 for r in rows])
    runs = []
    for i in (0,1):
        with (folder/f'run{i}.jsonl').open() as f:
            runs.append([[sum(t for a,t in r['samples'] if a==k)/64000 for k in 'jc']
                         for r in map(json.loads,f)])
    times.append(np.mean(runs,axis=0))
    s = json.loads((folder/'summary.json').read_text())
    assert all(b['fastest']=='j' for b in s['narrow']['blocks'])
    assert np.allclose(times[-1].mean(0),[s['mean_us'][k] for k in 'jc'])
masks = np.array(masks)
times = np.array(times)
means = np.array([times[masks==vote].mean(0) for vote in (False,True)])
blended = np.array([means[mask.astype(int)].mean(0) for mask in masks])
print(json.dumps(dict(enter=int((~masks[0]&masks[1]).sum()),
    leave=int((masks[0]&~masks[1]).sum()),pooled_us=means.tolist(),
    speed_at_pooled_costs=(blended[:,0]/blended[:,1]).tolist()),indent=2))
