"""Finite differences and independent trajectory replay for R176."""
import sys
import random
import json
from pathlib import Path
import numpy as np
sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
from r173 import objective, m


def gradient_check():
    rng = np.random.default_rng(173)
    x = rng.integers(-1,2,(8,2,28))
    y = rng.integers(2,size=(2,28))
    z = rng.normal(size=(2,36))
    _,g = objective(z,x,y)
    numerical = np.zeros_like(g)
    for i in range(36):
        delta = np.zeros_like(z)
        delta[:,i] = 1e-5
        numerical[:,i] = (objective(z+delta,x,y)[0]-objective(z-delta,x,y)[0])/2e-5
    error = abs(g-numerical).max()
    assert error<1e-8
    return error


def run(t,a,bits):
    states = np.zeros(64,dtype=int)
    for bit in bits.T:
        states = np.array(t)[states*2+bit]
    return (a>>states)&1


def pair_sum(x):
    return (x[:,0]+x[:,1])+(x[:,2]+x[:,3])


report = dict(gradient_error=gradient_check())
cat = m.build_catalog()
root = Path(sys.argv[1])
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
for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165,'165b',166,167,168,169,170,175):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
train = json.loads(Path('results/r144/meta.json').read_text())['train']
questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24
assert len(set(pool)-set(train))==13333
set_train = set(train)
families = sorted({t for t,a,l in cat})
held = set(random.Random(17690).sample(families,len(families)//2))
kept = np.array([i for i,c in enumerate(cat) if c[0] not in held])
ids = random.Random(17600).sample([i for i in pool if i not in set_train and cat[i][0] in held],384)


def five():
    rng = random.Random(17699)
    seen = set()
    while len(seen)<384:
        t = rng.choices(range(5),k=10)
        a = rng.randrange(1,31)
        signatures = []
        reached = {}
        for start in range(5):
            answers = []
            for w in m.WORDS[:31]:
                h = start
                for ch in w:
                    h = t[2*h+(ch=='b')]
                answers.append((a>>h)&1)
                if start==0:
                    reached.setdefault(h,len(reached))
            signatures.append(tuple(answers))
        if len(reached)!=5 or len(set(signatures))!=5:
            continue
        u = tuple(reached[t[2*i+b]] for i in reached for b in (0,1))
        v = sum(1<<j for i,j in reached.items() if a>>i&1)
        if (u,v) not in seen:
            seen.add((u,v))
            yield [list(u),v]


five_ids = list(five())
bounds = []
for block,seed in enumerate(range(17601,17604)):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert len(rows)==256
    stats = report[seed] = {}
    gold = []
    exact = {k:[] for k in 'DHR'}
    for i,r in enumerate(rows):
        pos = 128*block+i%128
        gt = r['gold']
        if i<128:
            assert r['target']==ids[pos]
            assert gt==[list(cat[ids[pos]][0]),cat[ids[pos]][1]]
        else:
            assert r['target'] is None and gt==five_ids[pos]
        key = seed*1000+i
        assert key==r['key'] and len(r['trace'])==48
        noise = random.Random(key)
        loss = np.zeros(len(cat),np.uint8)
        for j,(q,y) in enumerate(r['trace']):
            if j<12:
                assert q==questions[j]
            else:
                top = kept[loss[kept].argsort(kind='stable')[:16]]
                options = np.flatnonzero(cols[:,top[0]]!=cols[:,top[1]])
                votes = cols[:,top].sum(1,dtype=np.int32)
                assert q==options[(votes[options]*(16-votes[options])).argmax()]
            assert y==m.accepts(*gt,m.WORDS[q])^int(noise.random()<.05)
            loss += cols[q]^y
        assert r['chosen']==loss.argmin() and r['restricted']==kept[loss[kept].argmin()]
        rng = random.Random(key+500000000)
        bits = np.array([int(ch=='b') for ch in rng.choices('ab',k=4352)]).reshape(64,68)
        order = rng.sample('DHRS',4)
        assert [k for k,t in r['samples']]==sum((order[j:]+order[:j] for j in range(4)),[])
        w = np.array(r['weights'],np.float32)
        trans = w[:,:32].reshape(4,2,4,4)
        assert np.all((0<=w)&(w<=1)) and np.allclose(trans.sum(3),1)
        # Recover observation MSE from stored float32 weights independently.
        errors = []
        for q,y in r['trace']:
            h = np.tile([1.,0.,0.,0.],(4,1))
            for ch in m.WORDS[q]:
                h = np.einsum('ij,ijk->ik',h,trans[:,int(ch=='b')])
            errors.append(((h*w[:,32:]).sum(1)-y)**2)
        assert np.allclose(np.mean(errors,0),r['mse'],atol=1e-6,rtol=0)
        j = r['best']
        assert j==np.argmin(r['mse'][:4])
        h = np.zeros((4,64,4),np.float32)
        h[:,:,0] = 1
        for bit in bits.T:
            x = trans[:,bit]*h[:,:,:,None]
            h = (x[:,:,0]+x[:,:,1])+(x[:,:,2]+x[:,:,3])
        v = h*w[:,None,32:]
        pred = ((v[:,:,0]+v[:,:,1])+(v[:,:,2]+v[:,:,3])>=.5).astype(int)
        for arm,k in [('S',j)]:
            assert pred[k].tolist()==r['outputs'][arm]
        t = [int(trans[j,k%2,k//2].argmax()) for k in range(8)]
        a = int((w[j,32:]>=.5)@np.array([1,2,4,8]))
        assert r['hard']==t+[a]
        assert run(t,a,bits).tolist()==r['outputs']['H']
        assert run(*cat[r['chosen']][:2],bits).tolist()==r['outputs']['D']
        assert run(*cat[r['restricted']][:2],bits).tolist()==r['outputs']['R']
        gold.append(run(*gt,bits))
        for k,machine in [('D',cat[r['chosen']][:2]),('H',(t,a)),('R',cat[r['restricted']][:2])]:
            exact[k].append(m.equivalent(machine,gt))
    assert not any(exact['R']) and not any(exact['D'][128:]+exact['H'][128:])
    stats['fit_ns'] = (sum(rows[0]['batch_fit_ns'])+rows[0]['select_ns'])/256
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))
    for n,start in [(4,0),(5,128)]:
        sub = rows[start:start+128]
        b = stats[n] = {}
        acc = {}
        for k in 'RDHS':
            acc[k] = (np.array([r['outputs'][k] for r in sub])==gold[start:start+128]).mean(1)
            times = np.array([t for r in sub for arm,t in r['samples'] if k==arm])/16
            assert len(times)==512 and times.min()>0
            b[k] = dict(accuracy=acc[k].mean(),exact=sum(exact[k][start:start+128]) if k!='S' else None,
                        mean_ns=times.mean(),range_ns=np.quantile(times,[0,.5,1]).tolist())
        for k in ['acquire_ns','reopen_ns','h_ns']:
            b[k] = np.mean([r[k] for r in sub])
        for u,v in ('SR','DR','DS','HS'):
            diff = acc[u]-acc[v]
            b[u+v] = [diff.mean(),*np.quantile(diff[ix].mean(1),[.025,.975]),
                      int(sum(diff>0)),int(sum(diff<0))]
        if n==4:
            bounds.append(b['SR'])
report['decision'] = ('PASS' if all(b[1]>=.03 for b in bounds) else
                      'FAIL' if all(b[2]<.03 for b in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
