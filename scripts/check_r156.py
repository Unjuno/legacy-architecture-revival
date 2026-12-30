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
for cycle in (*range(133,140),142,143,144,147,150,152,154):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
excluded.update(json.loads(Path('results/r144/meta.json').read_text())['train'])
pool = sorted(set(range(len(cat)))-excluded)
meta = json.loads(Path('results/r152/panels.json').read_text())
train = json.loads(Path('results/r144/meta.json').read_text())['train']
codes = np.zeros(len(train),dtype=np.int64)
for j,word in enumerate(meta['panel']):
    order = codes.argsort()
    starts = np.r_[0,np.flatnonzero(np.diff(codes[order]))+1]
    sizes = np.diff(np.r_[starts,len(order)])
    count = np.add.reduceat(cols[:,np.array(train)[order]],starts,axis=1,dtype=np.int64)
    remain = ((count*(count-1)+(sizes-count)*(sizes-count-1))//2).sum(1)
    remain[meta['panel'][:j]] = 10**9
    assert word==remain.argmin()
    assert meta['scores'][j]==sum(sizes*(sizes-1)//2)-remain[word]
    codes = 2*codes+cols[word,train]
assert len(set(meta['panel']))==24
report = {}
bounds = []
for seed in range(15601,15604):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert [r['target'] for r in rows]==random.Random(seed).sample(pool,512)
    block = report[seed] = {}
    panels = dict(selected=meta['panel'][:12],uniform=random.Random(seed+700000000).sample(range(511),12))
    rng = random.Random(seed+800000000)
    remaining = set(range(511))
    panels['length'] = []
    for q in panels['selected']:
        w = rng.choice(sorted(i for i in remaining if (i+1).bit_length()==(q+1).bit_length()))
        remaining.remove(w)
        panels['length'].append(w)
    for arm in ['continue',*panels]:
        for i,r in enumerate(rows):
            key = seed*1000+i
            assert key==r['key']
            z = r[arm]
            loss = np.zeros(len(cat),np.uint8)
            initial = random.Random(key).sample(range(511),12)
            repeat = random.Random(key+700000000)

            noise = random.Random(key+900000000)
            assert len(z['trace'])==24
            for j,(q,y) in enumerate(z['trace']):
                if arm!='continue' and j<12:
                    assert q==panels[arm][j]
                elif j<12:
                    assert q==initial[j]
                else:
                    ids = loss.argsort(kind='stable')[:128]
                    opts = np.where(cols[:,ids[0]]!=cols[:,ids[1]])[0]
                    answers = cols[np.ix_(opts,ids)]
                    count = answers.sum(axis=1,dtype=np.int32)
                    assert q==opts[(count*(128-count)).argmax()]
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
                          agreement=sum(r[arm]['agree'] for r in rows)/2**73,
                          us=np.quantile(np.c_[t,t.sum(1)],[0,.5,1],axis=0).tolist())
        offline = json.loads((Path(sys.argv[1])/'offline.json').read_text())[str(seed)][arm]
        block[arm]['projected_s'] = {k:offline/1e9+k*t.sum(1).mean()/1e6 for k in (100,10000,1000000)}
    idx = np.random.default_rng(seed).integers(512,size=(10000,512))
    def total(a):
        return np.array([r[a]['build_ns']+r[a]['run_ns'] for r in rows])
    arm = 'selected'
    for other in ('continue','uniform','length'):
        delta = np.array([int(r[arm]['exact'])-int(r[other]['exact']) for r in rows])
        ci = np.quantile(delta[idx].mean(1),[.025,.975])
        ratio = total(arm)[idx].sum(1)/total(other)[idx].sum(1)
        tc = np.quantile(ratio,[.025,.975])
        block[arm]['vs_'+other] = dict(exact=[delta.mean(),*ci,int(sum(delta>0)),int(sum(delta<0))],
                                 time=[total(arm).sum()/total(other).sum(),*tc])
        if other=='continue':
            bounds.append([delta.mean(),*ci])
report['decision'] = 'UNCERTAIN' if any(l==u for d,l,u in bounds) else (
    'PASS' if all(d>=.03 and l>0 for d,l,u in bounds) else
    'FAIL' if all(u<.03 for d,l,u in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
