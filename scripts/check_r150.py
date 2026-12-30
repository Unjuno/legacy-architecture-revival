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
for cycle in (*range(133,140),142,143,144,147):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
excluded.update(json.loads(Path('results/r144/meta.json').read_text())['train'])
pool = sorted(set(range(len(cat)))-excluded)
graphs = np.unique(np.array([c[0] for c in cat]),axis=0,return_inverse=True)[1].reshape(-1)
report = {}
bounds = []
for seed in range(15001,15004):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert [r['target'] for r in rows]==random.Random(seed).sample(pool,256)
    block = report[seed] = {}
    for arm in ['graph','known','continue']:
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
                    answers = cols[np.ix_(opts,ids)]
                    if arm=='known':
                        weights = [10**8//19**int(loss[k]-loss[ids[0]]) for k in ids]
                        count = answers @ weights
                        total = sum(weights)
                        assert q==max(zip(opts,map(int,count)),key=lambda x:x[1]*(total-x[1]))[0]
                    else:
                        count = answers.sum(axis=1,dtype=np.int32)
                        score = count*(128-count)
                        if arm=='graph':
                            g = graphs[ids]
                            left,right = np.nonzero(np.triu(g[:,None]==g,1))
                            score -= (answers[:,left]!=answers[:,right]).sum(1,dtype=np.int32)
                        assert q==opts[score.argmax()]
                assert y==(int(cols[q,r['target']]) ^ int(noise.random()<.05))
                loss += cols[q]^y
            assert z['chosen']==loss.argmin()
            a,b = cat[r['target']],cat[z['chosen']]
            assert z['topology']==(a[0]==b[0])
            assert z['exact']==(a==b) and z['agree']==backward(a,b)
            rng = random.Random(key+500000000)
            assert len(z['outputs'])==64
            for y in z['outputs']:
                state = 0
                for ch in rng.choices('ab',k=64):
                    state = b[0][2*state+int(ch=='b')]
                assert y==(b[1]>>state)%2
        t = np.array([[r[arm][f] for f in ('build_ns','run_ns')] for r in rows])/1000
        block[arm] = dict(topology=sum(r[arm]['topology'] for r in rows),
                          exact=sum(r[arm]['exact'] for r in rows),
                          agreement=sum(r[arm]['agree'] for r in rows)/2**72,
                          us=np.quantile(np.c_[t,t.sum(1)],[0,.5,1],axis=0).tolist())
    for arm in ('graph','known'):
        block[arm]['divergences'] = sum(r[arm]['trace']!=r['continue']['trace'] for r in rows)
        for field in ('topology','exact'):
            delta = np.array([int(r[arm][field])-int(r['continue'][field]) for r in rows])
            samples = np.random.default_rng(seed).choice(delta,(10000,256)).mean(axis=1)
            ci = np.quantile(samples,[.025,.975])
            if arm=='graph' and field=='topology':
                bounds.append([delta.mean(),*ci])
            block[arm][field+'_difference'] = [delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))]
report['decision'] = 'UNCERTAIN' if any(l==u for d,l,u in bounds) else (
    'PASS' if all(d>=.05 and l>0 for d,l,u in bounds) else
    'FAIL' if all(u<.05 for d,l,u in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
