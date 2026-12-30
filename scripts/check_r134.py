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
counts = np.ones(128,dtype=int)
for path in Path('results/r133').glob('*.jsonl'):
    for row in map(json.loads,open(path)):
        excluded.add(row['target'])
        loss = np.zeros(len(cat),np.uint8)
        for j,(q,y) in enumerate(row['continue']['trace']):
            if j>=20:
                counts += loss.argsort(kind='stable')[:128]==row['target']
            loss += cols[q]^y
assert counts.tolist()==json.load(open(Path(sys.argv[1])/'fit.json'))['counts']
pool = sorted(set(range(len(cat)))-excluded)
report = {}
bounds = []
for seed in range(13401,13404):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert [r['target'] for r in rows]==random.Random(seed).sample(pool,256)
    block = report[seed] = {}
    for arm in ['learned','fixed','continue']:
        for i,r in enumerate(rows):
            key = seed*1000+i
            assert key==r['key']
            z = r[arm]
            loss = np.zeros(len(cat),np.uint8)
            initial = random.Random(key).sample(range(511),12)
            repeat = random.Random(key+700000000)
            assert z['trace'][:20]==r['continue']['trace'][:20]
            noise = random.Random(key+900000000)
            assert len(z['trace'])==24
            for j,(q,y) in enumerate(z['trace']):
                if j<12:
                    assert q==initial[j]
                else:
                    ids = loss.argsort(kind='stable')[:128]
                    opts = np.where(cols[:,ids[0]]!=cols[:,ids[1]])[0]
                    weights = np.ones(128,dtype=int)
                    if j>=20:
                        if arm=='fixed':
                            weights = 1024//np.arange(1,129)
                        elif arm=='learned':
                            weights = counts
                    p = cols[np.ix_(opts,ids)] @ weights
                    assert q==opts[(p*(weights.sum()-p)).argmax()]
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
    for other in ('continue','fixed'):
        delta = np.array([(int(r['learned']['exact'])-int(r[other]['exact'])) for r in rows])
        samples = np.random.default_rng(seed).choice(delta,(10000,256)).mean(axis=1)
        ci = np.quantile(samples,[.025,.975])
        if other=='continue': bounds.append(ci)
        block[other+'_difference'] = [delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))]
report['decision'] = 'PASS' if min(x[0] for x in bounds)>0 and min(v["continue_difference"][0] for v in report.values())>=.05 else (
    'FAIL' if max(x[1] for x in bounds)<.05 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
