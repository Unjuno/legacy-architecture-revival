"""Finite differences and independent trajectory replay for R175."""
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
for cycle in (*range(133,140),142,143,144,147,150,152,154,156,157,158,159,160,161,162,163,164,165,'165b',166,167,168,169,170):
    for path in Path(f'results/r{cycle}').glob('*.jsonl'):
        excluded.update(json.loads(line)['target'] for line in open(path))
pool = sorted(set(range(len(cat)))-excluded)
root = Path(sys.argv[1])
meta = json.loads((root/'meta.json').read_text())
train = json.loads(Path('results/r144/meta.json').read_text())['train']
questions = json.loads(Path('results/r152/panels.json').read_text())['panel']
assert len(set(questions))==len(questions)==24
assert len(set(pool)-set(train))==14101
ids = random.Random(17500).sample(sorted(set(pool)-set(train)),768)

memory = json.loads((root/'memory.json').read_text())
bounds = []
for block,seed in enumerate(range(17501,17504)):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    assert [r['target'] for r in rows]==ids[256*block:256*(block+1)]
    stats = report[seed] = {}
    gold,oracle = [],[]
    for i,r in enumerate(rows):
        key = seed*1000+i
        assert key==r['key'] and len(r['trace'])==48
        noise = random.Random(key)
        loss = np.zeros(len(cat),np.uint8)
        for j,(q,y) in enumerate(r['trace']):
            if j<12:
                assert q==questions[j]
            else:
                top = loss.argsort(kind='stable')[:16]
                options = np.flatnonzero(cols[:,top[0]]!=cols[:,top[1]])
                votes = cols[:,top].sum(1,dtype=np.int32)
                assert q==options[(votes[options]*(16-votes[options])).argmax()]
            assert y==int(cols[q,r['target']])^int(noise.random()<.05)
            loss += cols[q]^y
        assert r['chosen']==loss.argmin()
        rng = random.Random(key+500000000)
        bits = np.array([int(ch=='b') for ch in rng.choices('ab',k=4288)]).reshape(64,67)
        order = rng.sample('DHAS',4)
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
        for arm,k in [('A',0),('S',j)]:
            assert pred[k].tolist()==r['outputs'][arm]
        t = [int(trans[j,k%2,k//2].argmax()) for k in range(8)]
        a = int((w[j,32:]>=.5)@np.array([1,2,4,8]))
        assert r['hard']==t+[a]
        assert run(t,a,bits).tolist()==r['outputs']['H']
        assert run(*cat[r['chosen']][:2],bits).tolist()==r['outputs']['D']
        gold.append(run(*cat[r['target']][:2],bits))
        oracle.append((pred[:4]==gold[-1]).mean(1).max())
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    acc = {}
    costs = np.array(rows[0]['batch_fit_ns'])/256
    stats.update(oracle=np.mean(oracle),best_counts=np.bincount([r['best'] for r in rows],minlength=4).tolist(),
                 select_ns=rows[0]['select_ns']/256)
    for arm in 'DHAS':
        samples = np.array([[t for k,t in r['samples'] if k==arm] for r in rows])/16
        assert samples.shape==(256,4) and samples.min()>0
        acc[arm] = (np.array([r['outputs'][arm] for r in rows])==gold).mean(1)
        stats[arm] = dict(accuracy=acc[arm].mean(),ns=samples.mean(),
                          wall_range=np.quantile(samples,[0,.5,1]).tolist())
        if arm in 'AS':
            stats[arm]['mse'] = np.mean([r['mse'][dict(A=0,S=r['best'])[arm]] for r in rows])
            stats[arm]['fit_ns'] = dict(A=costs[0],S=costs[:4].sum()+stats['select_ns'])[arm]
    def interval(v):
        return np.quantile(v,[1/120,119/120]).tolist()
    stats['teacher'] = [acc['S'].mean(),*interval(acc['S'][ix].mean(1))]
    for a,b in ('SA','DS','HS'):
        diff = acc[a]-acc[b]
        stats[a+b] = [diff.mean(),*interval(diff[ix].mean(1)),int(sum(diff>0)),int(sum(diff<0))]
    h,s = [np.array([np.mean([t for k,t in r['samples'] if k==arm]) for r in rows]) for arm in 'HS']
    stats['ratio'] = [h.mean()/s.mean(),*interval(h[ix].sum(1)/s[ix].sum(1))]
    stats['peak_kib'] = {k:np.median(memory[str(seed)][k]) for k in 'HS'}
    stats['acquire_ns'] = np.mean([r['acquire_ns'] for r in rows])
    stats['h_ns'] = np.mean([r['h_ns'] for r in rows])
    bounds.append([stats[k] for k in ('teacher','HS','ratio')]+[stats['peak_kib']])
passed = all(t[1]>=.95 and g[1]>=-.01 and v[2]<=.5 and p['H']<=p['S']
             and all(x[1]<x[2] for x in (t,g,v)) for t,g,v,p in bounds)
failed = (all(t[2]<.95 for t,g,v,p in bounds) or all(g[2]<-.01 for t,g,v,p in bounds)
          or all(v[1]>.5 for t,g,v,p in bounds) or all(p['H']>p['S'] for t,g,v,p in bounds))
report['decision'] = 'PASS' if passed else 'FAIL' if failed else 'UNCERTAIN'
print(json.dumps(report,indent=2))
