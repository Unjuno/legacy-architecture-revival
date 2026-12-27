"""Dense acquisition replay and backward exact agreement counts."""
import sys
import json
import random
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m


def backward(a,b):
    pairs = [(i,j) for i in range(4) for j in range(4)]
    edges = [[4*a[0][2*i+s]+b[0][2*j+s] for s in range(2)] for i,j in pairs]
    v = [int((a[1]>>i)%2==(b[1]>>j)%2) for i,j in pairs]
    for _ in range(64):
        v = [v[x]+v[y] for x,y in edges]
    return v[0]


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
for cycle in (*range(133,140),142):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
from fractions import Fraction
errors = 0
for train in range(13901,13904):
    for row in map(json.loads,open(f'results/r139/{train}.jsonl')):
        q,y = np.array(row['48']['trace'][:24]).T
        errors += int(np.count_nonzero(cols[q,row['target']]!=y))
fit = json.loads((Path(sys.argv[1])/'fit.json').read_text())
assert errors==fit['flips'] and fit['total']==36864
odds = dict(fit=Fraction(errors,36864-errors),known=Fraction(1,19), **{'continue':Fraction(1)})
lookup = {arm:np.array([int(100000000*v**i) for i in range(25)]) for arm,v in odds.items()}
for name in ('known','fit'):
    v = odds[name]
    lookup[name+'_exact'] = np.array([int(v**i*v.denominator**24) for i in range(25)],dtype=object)
report = {}
bounds = []
for seed in range(14301,14304):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert [r['target'] for r in rows]==random.Random(seed).sample(pool,256)
    block = report[seed] = {}
    for arm in lookup:
        for i,r in enumerate(rows):
            key = seed*1000+i
            assert key==r['key']
            z = r[arm]
            loss = np.zeros(len(cat),np.uint8)
            initial = random.Random(key).sample(range(511),12)
            repeat = random.Random(key+700000000)
            assert z['trace'][:12]==r['continue']['trace'][:12]
            noise = random.Random(key+900000000)
            assert len(z['trace'])==24
            for j,(q,y) in enumerate(z['trace']):
                if j<12:
                    assert q==initial[j]
                else:
                    ids = loss.argsort(kind='stable')[:128]
                    opts = np.where(cols[:,ids[0]]!=cols[:,ids[1]])[0]
                    weights = lookup[arm][loss[ids]-loss[ids[0]]]
                    votes = cols[np.ix_(opts,ids)] @ weights
                    total = int(sum(weights))
                    assert q==max(zip(opts,map(int,votes)),key=lambda x:x[1]*(total-x[1]))[0]
                assert y==(int(cols[q,r['target']]) ^ int(noise.random()<.05))
                loss += cols[q]^y
            assert z['chosen']==loss.argmin()
            a,b = cat[r['target']],cat[z['chosen']]
            assert z['exact']==(a==b) and z['agree']==backward(a,b)
            rng = random.Random(key+500000000)
            assert len(z['outputs'])==64
            for y in z['outputs']:
                state = 0
                for ch in rng.choices('ab',k=64):
                    state = b[0][2*state+int(ch=='b')]
                assert y==(b[1]>>state)%2
        block[arm] = [sum(r[arm]['exact'] for r in rows),
                      sum(r[arm]['agree'] for r in rows)/2**72,
                      *[np.median([r[arm][field] for r in rows])/1000 for field in ('build_ns','run_ns')]]
    for a,b in [('known_exact','known'),('fit_exact','fit'),('fit_exact','known_exact'),('fit_exact','continue')]:
        delta = np.array([int(r[a]['exact'])-int(r[b]['exact']) for r in rows])
        samples = np.random.default_rng(seed).choice(delta,(10000,256)).mean(axis=1)
        ci = np.quantile(samples,[.025,.975])
        if b=='known':
            bounds.append(ci)
        block[a+'-'+b] = [delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0)),
                          sum(r[a]['trace']!=r[b]['trace'] for r in rows),
                          sum(r[a]['chosen']!=r[b]['chosen'] for r in rows)]
report['decision'] = 'PASS' if min(x[0] for x in bounds)>=.02 else (
    'FAIL' if max(x[1] for x in bounds)<.02 else 'UNCERTAIN')
if any(l==u for l,u in bounds):
    report['decision'] = 'UNCERTAIN'
print(json.dumps(report,indent=2))
