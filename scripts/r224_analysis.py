"""Analyze cold jobs, charging offline generation once per reusable file."""
import json
import math
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
manifest = json.loads((root/'manifest.json').read_text())
sequence = list(map(json.loads,(root/'sequence.jsonl').open()))
expected = []
blocks = []
for seed in range(22201,22204):
    rng = random.Random(seed)
    for rep in range(3):
        expected.extend([[seed,rep,a] for a in rng.sample('DCF',3)])
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    summaries = {}
    samples = {}
    for a in 'DCF':
        data = [json.loads((root/f'{seed}-{rep}-{a}.json').read_text()) for rep in range(3)]
        assert all((r['seed'],r['rep'],r['arm'])==(seed,i,a) for i,r in enumerate(data))
        scans = np.array([r['scan_ns'] for r in data])
        assert scans.shape==(3,128)
        setup = np.array([r['setup_ns'] for r in data])
        total = setup+scans.sum(1)
        draws = np.array([s[ix].sum(1) for s in scans])
        samples[a] = np.median(draws+setup[:,None],axis=0)
        summaries[a] = dict(setup_ns=setup.tolist(),scan_ns=scans.sum(1).tolist(),
                            first_ns=scans[:,0].tolist(),cold_ns=total.tolist(),
                            median_ns=np.median(total),peak_KiB=[r['peak_KiB'] for r in data])
        if a!='D':
            saved = summaries['D']['median_ns']-np.median(total)
            cost = manifest['build_ns']+manifest[a]['write_ns']
            summaries[a]['reuse_jobs'] = math.ceil(cost/saved) if saved>0 else None
    ci = np.quantile(samples['D']/samples['C'],[.025,.975]).tolist()
    blocks.append(dict(seed=seed,arms=summaries,ci=ci,
                       speed=summaries['D']['median_ns']/summaries['C']['median_ns']))
assert expected==sequence
decision = ('PASS' if all(2<=b['ci'][0]<b['ci'][1] for b in blocks) else
            'FAIL' if all(b['ci'][1]<2 for b in blocks) else 'UNCERTAIN')
with (root/'summary.json').open('x') as out:
    json.dump(dict(decision=decision,blocks=blocks),out,indent=2)
print(decision)
for b in blocks:
    print(b['seed'],b['speed'],b['ci'],[v.get('reuse_jobs') for v in b['arms'].values()])
for a in 'DCF':
    print(a)
    for field in ('setup_ns','scan_ns','first_ns','cold_ns','peak_KiB'):
        x = np.array([b['arms'][a][field] for b in blocks])
        print(field,np.min(x),np.median(x),np.max(x))
