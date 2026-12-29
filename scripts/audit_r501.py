"""Reconstruct all exported tables independently with NumPy and price warm use."""
from pathlib import Path
import json
from statistics import median
import sys
import numpy as np

root = Path(sys.argv[1])
source = Path('results/r500/499.bin').read_bytes()
meta = json.loads((root/'meta.json').read_text())
report = json.loads((root/'summary.json').read_text())
records = [json.loads(line) for line in (root/'blocks.jsonl').read_text().splitlines()]
assert [r['seed'] for r in records]==list(range(50101,50122))
for i,r in enumerate(records):
    assert r['fit']==501+i%3
    for k in ('good','wrong','downstream','checksum'):
        assert len({a[k] for a in r['block'].values()})==1
ratios = sorted(r['block']['online']['ns']/r['block']['table']['ns'] for r in records)
assert ratios[5:16:10]==report['ratio']['interval']
assert ratios[10]==report['ratio']['median']
for arm in ('direct','table','online'):
    for k in ('ns','load_ns','peak_kib'):
        assert median(r['block'][arm][k] for r in records)==report[arm][k]['median']
fits = []
for seed in ('501','502','503'):
    data = (root/f'{seed}.bin').read_bytes()
    assert data[:2189]==(root/'skeleton.bin').read_bytes()
    x = np.frombuffer(data,dtype='<f4',offset=2189).astype(float)
    a,b,w = np.split(x,[105*96,121*96])
    z = np.maximum(a.reshape(105,1,96)+b.reshape(1,16,96),0)@w.reshape(96,49)
    assert np.isfinite(z).all()
    rows = np.frombuffer(data[194:2189],dtype='u1').reshape(105,19)
    table = data[:194]+np.hstack((rows,z.argmax(axis=2).astype('u1'))).tobytes()
    assert table==source==(root/f'{seed}.table').read_bytes()
    fit = json.loads((root/f'{seed}.json').read_text())
    assert fit['margins'][-1]>=1
    fits.append(fit['fit_ns']+fit['prep_ns'])
cost = {}
for n in (100,10000,1000000):
    cost[n] = {}
    for arm in ('direct','online','table'):
        extra = 0 if arm=='direct' else median(fits)
        if arm=='table':
            extra += median(meta['compile_ns'].values())
        cost[n][arm] = (extra+report[arm]['load_ns']['median']+n*report[arm]['ns']['median']/65536)/1e6
print(json.dumps(dict(incremental_ms=cost,fit_plus_prep_ns=fits),indent=2))
