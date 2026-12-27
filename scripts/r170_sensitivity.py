"""Post hoc warm repetition and contiguous task grouping sensitivity."""
from pathlib import Path
import sys
import json
import numpy as np

report = {}
for seed in range(17001,17004):
    rows = list(map(json.loads,(Path(sys.argv[1])/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    times = np.array([[r[a]['samples'] for r in rows] for a in 'BF'])/1000
    wall = times[:,:,:,:2].sum(-1)
    out = report[seed] = {}
    for name,sample in [('first',wall[:,:,0]),('later',wall[:,:,1:].mean(2)),
                        ('all',wall.mean(2))]:
        grouped = sample.reshape(2,16,16).sum(2)
        ix = np.random.default_rng(seed+1000).integers(16,size=(10000,16))
        ratios = grouped[1,ix].sum(1)/grouped[0,ix].sum(1)
        out[name] = [sample[1].mean()/sample[0].mean(),*np.quantile(ratios,[.025,.975])]
    out['wall_minus_cpu_us'] = np.quantile(wall-times[:,:,:,2],[.5,.95,.99,1],axis=(1,2)).tolist()
print(json.dumps(report,indent=2))
