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
for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158):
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
from math import comb
report = dict(pool=len(pool), ceilings={})
assert len(pool)==25546-len({json.loads(l)['target'] for f in Path('results/r158').glob('*.jsonl') for l in open(f)})
for n in (24,25,26,32,40):
    slots = 2**n
    mass = 0
    for e in range(n+1):
        used = min(slots,len(pool)*comb(n,e))
        mass += used*9**(n-e)
        slots -= used
    assert slots==0
    report['ceilings'][n] = mass/(len(pool)*10**n)
bounds = []
for seed in range(15901,15904):
    rows = list(map(json.loads,open(Path(sys.argv[1])/f'{seed}.jsonl')))
    assert [r['target'] for r in rows]==random.Random(seed).sample(pool,256)
    block = report[seed] = {}
    for i,r in enumerate(rows):
        key = seed*1000+i
        assert key==r['key']
        loss = np.zeros(len(cat),np.uint8)
        initial = meta['panel'][:12]
        noise = random.Random(key+900000000)
        trace = r['40']['trace']
        assert len(trace)==40
        for j,(q,y) in enumerate(trace):
            if j<12:
                assert q==initial[j]
            else:
                ids = loss.argsort(kind='stable')[:128]
                opts = np.where(cols[:,ids[0]]!=cols[:,ids[1]])[0]
                answers = cols[np.ix_(opts,ids)]
                count = answers.sum(axis=1,dtype=np.int32)
                assert q==opts[(count*(128-count)).argmax()]
            assert y==(int(cols[q,r['target']]) ^ int(noise.random()<.10))
            loss += cols[q]^y
            if j+1 not in (24,26,32,40):
                continue
            z = r[str(j+1)]
            assert z['trace']==trace[:j+1]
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
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    for arm in ('24','26','32','40'):
        t = np.array([[r[arm][f] for f in ('build_ns','run_ns')] for r in rows])/1000
        block[arm] = dict(topology=sum(r[arm]['topology'] for r in rows),
                          exact=sum(r[arm]['exact'] for r in rows),
                          agreement=sum(r[arm]['agree'] for r in rows)/2**72,
                          us=np.quantile(np.c_[t,t.sum(1)],[0,.5,1],axis=0).tolist())
        p = block[arm]['exact']/256
        z = 1.95996398454
        half = z*np.sqrt(p*(1-p)/256+z*z/(4*256**2))
        ci = [(p+z*z/512+h)/(1+z*z/256) for h in (-half,half)]
        block[arm]['wilson'] = ci
        if arm=='32':
            bounds.append(ci)
        delta = np.array([int(r[arm]['exact'])-int(r['24']['exact']) for r in rows])
        block[arm]['vs24'] = [delta.mean(),*np.quantile(delta[ix].mean(1),[.025,.975]),
                              int(sum(delta>0)),int(sum(delta<0))]
report['decision'] = ('PASS' if all(l>.70 for l,u in bounds) else
                      'FAIL' if all(u<.70 for l,u in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
