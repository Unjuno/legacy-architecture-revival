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
for cycle in (133,134,135):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
report = {}
bounds = []
for seed in range(13601,13604):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert [r['target'] for r in rows]==random.Random(seed).sample(pool,256)
    block = report[seed] = {}
    for i,r in enumerate(rows):
        key = seed*1000+i
        assert key==r['key']
        loss = np.zeros(len(cat),np.uint8)
        initial = random.Random(key).sample(range(511),12)
        noise = random.Random(key+900000000)
        trace = r['48']['trace']
        assert len(trace)==48
        for j,(q,y) in enumerate(trace):
            if j<12:
                assert q==initial[j]
            else:
                ids = loss.argsort(kind='stable')[:128]
                opts = np.where(cols[:,ids[0]]!=cols[:,ids[1]])[0]
                votes = cols[np.ix_(opts,ids)].sum(axis=1)
                assert q==opts[(votes*(128-votes)).argmax()]
            assert y==(int(cols[q,r['target']]) ^ int(noise.random()<.05))
            loss += cols[q]^y
            if j+1 not in (24,34,48):
                continue
            z = r[str(j+1)]
            assert z['trace']==trace[:j+1]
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
    for arm in ('24','34','48'):
        times = np.array([[r[arm][k] for k in ('build_ns','run_ns')] for r in rows])/1000
        block[arm] = dict(exact=sum(r[arm]['exact'] for r in rows),
                          agreement=sum(r[arm]['agree'] for r in rows)/2**72,
                          us=np.quantile(np.c_[times,times.sum(axis=1)],[0,.5,1],axis=0).tolist())
    for arm,other in [('34','24'),('48','34')]:
        delta = np.array([int(r[arm]['exact'])-int(r[other]['exact']) for r in rows])
        samples = np.random.default_rng(seed).choice(delta,(10000,256)).mean(axis=1)
        ci = np.quantile(samples,[.025,.975])
        if arm=='34':
            bounds.append(ci)
        block[arm+'-'+other] = [delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))]
report['decision'] = 'PASS' if min(x[0] for x in bounds)>=.10 else (
    'FAIL' if max(x[1] for x in bounds)<.10 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
