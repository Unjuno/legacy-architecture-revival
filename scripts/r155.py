"""Upper bound on recovery after a fixed prefix and adaptive suffix."""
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
shift = sys.argv[1:] == ['--r158']
extra = (154,156,157) if shift else ()
for cycle in (*range(133,140),142,143,144,147,150,152,*extra):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
excluded.update(json.loads(Path('results/r144/meta.json').read_text())['train'])
pool = sorted(set(range(len(cat)))-excluded)
import time
from fractions import Fraction


from math import comb


def bound(codes,p,s):
    n = p+s
    M = len(codes)
    current = np.bincount(codes,minlength=1<<p)
    previous = np.zeros_like(current)
    hist = []
    for j in range(p+1):
        assert current.min()>=0 and current.sum()==M*comb(p,j)
        hist.append(current)
        if j==p:
            break
        nxt = -(p-j+1)*previous
        for i in range(p):
            shape = (-1,2,1<<i)
            nxt.reshape(shape)[:] += current.reshape(shape)[:,::-1,:]
        assert not np.any(nxt%(j+1))
        previous,current = current,nxt//(j+1)
    assert np.all(sum(hist)==M)
    remaining = np.full_like(current,1<<s)
    taken = []
    for e in range(n+1):
        count = sum(hist[e-k]*comb(s,k) for k in range(max(0,e-p),min(e,s)+1))
        use = np.minimum(remaining,count)
        taken.append(int(use.sum()))
        remaining -= use
        if not remaining.any():
            break
    assert sum(taken)==1<<n
    numerator = sum(x*19**(n-i) for i,x in enumerate(taken))
    for y in (range(1<<p) if p<=8 else random.Random(15500+p).sample(range(1<<p),32)):
        brute = np.bincount([(int(x)^y).bit_count() for x in codes],minlength=p+1)
        assert all(brute[j]==h[y] for j,h in enumerate(hist))
    return Fraction(numerator,M*20**n),taken


for p in range(1,8):
    codes = random.Random(p).choices(range(1<<p),k=13)
    for s in range(5):
        mass = 0
        for y in range(1<<p):
            weights = [19**(p+s-(x^y).bit_count()-f.bit_count())
                       for x in codes for f in range(1<<s)]
            mass += sum(sorted(weights,reverse=True)[:1<<s])
        assert bound(codes,p,s)[0]==Fraction(mass,len(codes)*20**(p+s))
words = json.loads(Path('results/r152/panels.json').read_text())['panel']
report = dict(targets=len(pool))
last = Fraction(1)
for p in ((12,) if shift else (12,18,21)):
    codes = cols[np.ix_(words[:p],pool)].T @ (1<<np.arange(p,dtype=np.int64))
    value,taken = bound(codes,p,24-p)
    assert value<=last
    last = value
    report[p] = dict(upper=float(value),fraction=str(value),taken=taken)
    assert time.process_time()<180
if shift:
    high = Fraction(sum(x*9**(24-i) for i,x in enumerate(taken)),len(pool)*10**24)
    assert high <= last
    # Relax the fixed prefix entirely. Check the unconstrained transcript budget.
    report['adaptive10'] = {}
    for n in range(24,27):
        _,counts = bound(np.zeros(len(pool),dtype=int),0,n)
        v = Fraction(sum(x*9**(n-i) for i,x in enumerate(counts)),len(pool)*10**n)
        assert v >= high
        report['adaptive10'][n] = dict(upper=float(v),taken=counts)
    report['upper10'] = float(high)
    report['fraction10'] = str(high)
else:
    report['decision'] = 'PASS' if last<Fraction(7,10) else 'UNCERTAIN'
print(json.dumps(report,indent=2))
