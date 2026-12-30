"""Exact fixed membership panel recovery under independent flips."""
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
r163 = sys.argv[1:]==['--r163']
extra = (152,154,156,157,158,159,160,161,162) if r163 else ()
for cycle in (*range(133,140),142,143,144,147,150,*extra):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
excluded.update(json.loads(Path('results/r144/meta.json').read_text())['train'])
pool = sorted(set(range(len(cat)))-excluded)
import time
from fractions import Fraction


def distances(codes,n):
    # After each round the processed coordinates are free and all others must match.
    d = np.full(1<<n,n+1,np.uint8)
    d[codes] = 0
    for j in range(n):
        cube = d.reshape(-1,2,1<<j)
        a,b = cube[:,0],cube[:,1]
        np.minimum(a,b+1,out=a)
        np.minimum(b,a+1,out=b)
    return d


def verify(codes,n,d):
    support = set(map(int,codes))
    assert int((d==0).sum())==len(support)
    # Global certificate: support is exactly the zero set, all edges
    # change distance by at most one, and every positive vertex can descend.
    assert np.all(d[codes]==0)
    nearest = np.full_like(d,n+1)
    for i in range(n):
        a,b = d.reshape(-1,2,1<<i).transpose(1,0,2)
        left,right = nearest.reshape(-1,2,1<<i).transpose(1,0,2)
        np.minimum(left,b,out=left)
        np.minimum(right,a,out=right)
    assert np.all((d==0)|(nearest+1==d))
    neighbors = {w^(1<<i) for w in support for i in range(n)}
    assert int((d==1).sum())==len(neighbors-support)
    probes = range(1<<n) if n<=10 else random.Random(15300).sample(range(1<<n),64)
    for y in probes:
        assert d[y]==min((x^y).bit_count() for x in support)


for n in range(1,11):
    test = random.Random(n).choices(range(1<<n),k=n*n)
    verify(test,n,distances(test,n))
meta = json.loads(Path('results/r152/panels.json').read_text())
panels = {'selected':meta['panel'],**{k:v['words'] for k,v in meta['uniform'].items()}}
if r163:
    panels = {'selected':meta['panel']}
report = {}
for key,panel in panels.items():
    assert len(set(panel))==len(panel)==24
    codes = cols[np.ix_(panel,pool)].T @ (1<<np.arange(24,dtype=np.int64))
    d = distances(codes,24)
    verify(codes,24,d)
    hist = np.bincount(d).tolist()
    assert sum(hist)==2**24 and len(hist)<=25
    p = Fraction(sum(c*19**(24-i) for i,c in enumerate(hist)),len(pool)*20**24)
    report[key] = dict(targets=len(pool),hist=hist,noiseless=hist[0]/len(pool),
                       noisy=float(p),fraction=str(p))
    if key=='selected' and not r163:
        report['decision'] = 'PASS' if p>=Fraction(3,5) else 'FAIL'
    assert time.process_time()<180
print(json.dumps(report,indent=2))
