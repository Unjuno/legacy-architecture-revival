import sys
import json
import random
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m
cat = m.build_catalog()
cols = m.outcome_table(cat)[2].T.copy()
excluded = set()
for f in [Path('results/r122/tasks.jsonl'),*Path('results/r123').glob('*.jsonl'),
          *Path('results/r124').glob('*.jsonl')]:
    excluded.update(json.loads(line)['target'] for line in open(f))
for s in range(12301,12304):
    excluded.update(json.load(open(f'results/r123/{s}.fit'))[0])
    excluded.update(x[0] for x in json.load(open(f'results/r128/{s+500}-128.json'))['rows'])
for path in Path('results/r130').glob('*.jsonl'):
    excluded.update(json.loads(line)['target'] for line in open(path))
for path in Path('results/r132b').glob('*.jsonl'):
    excluded.update(json.loads(line)['target'] for line in open(path))
for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165,'165b'):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
train = json.loads(Path('results/r144/meta.json').read_text())['train']
questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24
assert len(set(pool)-set(train))==17941
from fractions import Fraction

eligible = np.zeros(len(cat),bool)
eligible[sorted(set(pool)-set(train))] = True
codes = cols[questions[:12]].T @ (1<<np.arange(12,dtype=np.uint16))
hist = {k:np.zeros(13,np.int64) for k in ('full','oracle')}
for y in range(4096):
    distances = np.bitwise_count(codes^y)
    actual = distances.argsort(kind='stable')[:16]
    best = np.partition(distances[eligible],15)[:16]
    assert len(best)==16
    hist['full'] += np.bincount(distances[actual[eligible[actual]]],minlength=13)
    hist['oracle'] += np.bincount(best,minlength=13)
    if y%127==0:
        brute = sorted((int(x)^y).bit_count() for x in codes[eligible])
        assert sorted(best)==brute[:16]
assert hist['oracle'].sum()==4096*16
report = {}
for name,h in hist.items():
    mass = sum(int(c)*19**(12-i) for i,c in enumerate(h))
    p = Fraction(mass,int(eligible.sum())*20**12)
    report[name] = dict(hist=h.tolist(),fraction=str(p),coverage=float(p))
assert report['full']['coverage']<=report['oracle']['coverage']<=1
print(json.dumps(report,indent=2))
