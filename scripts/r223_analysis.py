"""Resample matched tasks with all repetitions and observed setups intact."""
import json
from pathlib import Path
import random
import sys
import numpy as np

root = Path(sys.argv[1])
order = list(map(json.loads,(root/'sequence.jsonl').open()))
expected = []
blocks = []
peaks = True
for seed in range(22201,22204):
    rng = random.Random(seed)
    for rep in range(3):
        expected.extend([[seed,rep,a] for a in rng.sample('BTSD',4)])
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    summaries = {}
    samples = {}
    for a in 'BTSD':
        data = [json.loads((root/f'{seed}-{rep}-{a}.json').read_text()) for rep in range(3)]
        assert all((r['seed'],r['rep'],r['arm'])==(seed,i,a) for i,r in enumerate(data))
        scans = np.array([r['scan_ns'] for r in data])
        assert scans.shape==(3,128)
        setup = np.array([r['setup_ns'] for r in data])
        cold = setup+scans.sum(1)
        draws = np.array([s[ix].sum(1) for s in scans])
        samples[a] = np.median(draws+setup[:,None],axis=0)
        summaries[a] = dict(setup_ns=setup.tolist(),scan_ns=scans.sum(1).tolist(),
                            cold_ns=cold.tolist(),median_ns=np.median(cold),
                            peak_KiB=[r['peak_KiB'] for r in data],
                            bytes=data[0]['index_bytes'])
    peaks &= all(d<=b for d,b in zip(summaries['D']['peak_KiB'],summaries['B']['peak_KiB']))
    ci = np.quantile(samples['B']/samples['D'],[.025,.975]).tolist()
    ratio = summaries['B']['median_ns']/summaries['D']['median_ns']
    blocks.append(dict(seed=seed,arms=summaries,ci=ci,ratio=ratio))
assert order==expected
decision = ('FAIL' if not peaks or all(b['ci'][1]<2 for b in blocks) else
            'PASS' if all(2<=b['ci'][0]<b['ci'][1] for b in blocks) else 'UNCERTAIN')
with (root/'summary.json').open('x') as out:
    json.dump(dict(decision=decision,peak_pass=peaks,blocks=blocks),out,indent=2)
print(decision,peaks)
for b in blocks:
    print(b['seed'],b['ratio'],b['ci'],[round(a['median_ns']/1e9,3) for a in b['arms'].values()])
for arm in 'BTSD':
    print(arm)
    for field in ('setup_ns','scan_ns','cold_ns','peak_KiB'):
        x = np.array([b['arms'][arm][field] for b in blocks])
        print(field,np.min(x),np.median(x),np.max(x))
