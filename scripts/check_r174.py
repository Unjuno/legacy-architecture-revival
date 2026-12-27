"""Finite differences and independent trajectory replay for R174."""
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
bounds = []
for seed in range(17401,17404):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    prior = list(map(json.loads,Path(f'results/r170/{seed-400}.jsonl').read_text().splitlines()))
    old = list(map(json.loads,Path(f'results/r173/{seed-100}.jsonl').read_text().splitlines()))
    assert len(rows)==len(prior)==len(old)==256
    stats = report[seed] = {}
    gold,oracle = [],[]
    for i,(r,p) in enumerate(zip(rows,prior)):
        key = seed*1000+i
        assert key==r['key'] and r['target']==p['target'] and r['chosen']==p['F']['chosen']
        assert r['weights'][0]==old[i]['weights']
        rng = random.Random(key)
        bits = np.array([int(ch=='b') for ch in rng.choices('ab',k=4224)]).reshape(64,66)
        order = rng.sample('DHASL',5)
        assert [k for k,t in r['samples']]==sum((order[j:]+order[:j] for j in range(5)),[])
        w = np.array(r['weights'],np.float32)
        trans = w[:,:32].reshape(5,2,4,4)
        assert np.all((0<=w)&(w<=1)) and np.allclose(trans.sum(3),1)
        # Recover observation MSE from stored float32 weights independently.
        errors = []
        for q,y in p['F']['trace']:
            h = np.tile([1.,0.,0.,0.],(5,1))
            for ch in m.WORDS[q]:
                h = np.einsum('ij,ijk->ik',h,trans[:,int(ch=='b')])
            errors.append(((h*w[:,32:]).sum(1)-y)**2)
        assert np.allclose(np.mean(errors,0),r['mse'],atol=1e-6,rtol=0)
        j = r['best']
        assert j==np.argmin(r['mse'][:4])
        h = np.zeros((5,64,4),np.float32)
        h[:,:,0] = 1
        for bit in bits.T:
            x = trans[:,bit]*h[:,:,:,None]
            h = (x[:,:,0]+x[:,:,1])+(x[:,:,2]+x[:,:,3])
        v = h*w[:,None,32:]
        pred = ((v[:,:,0]+v[:,:,1])+(v[:,:,2]+v[:,:,3])>=.5).astype(int)
        for arm,k in [('A',0),('S',j),('L',4)]:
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
    for arm in 'DHASL':
        samples = np.array([[t for k,t in r['samples'] if k==arm] for r in rows])/16
        assert samples.shape==(256,5) and samples.min()>0
        acc[arm] = (np.array([r['outputs'][arm] for r in rows])==gold).mean(1)
        stats[arm] = dict(accuracy=acc[arm].mean(),ns=samples.mean(),
                          wall_range=np.quantile(samples,[0,.5,1]).tolist())
        if arm in 'ASL':
            stats[arm]['mse'] = np.mean([r['mse'][dict(A=0,S=r['best'],L=4)[arm]] for r in rows])
            stats[arm]['fit_ns'] = dict(A=costs[0],S=costs[:4].sum()+stats['select_ns'],L=costs[4])[arm]
    for a,b in ('SA','SL','LA','DS','HS'):
        diff = acc[a]-acc[b]
        stats[a+b] = [diff.mean(),*np.quantile(diff[ix].mean(1),[.025,.975]),
                      int(sum(diff>0)),int(sum(diff<0))]
    bounds.append(stats['SA'])
report['decision'] = ('PASS' if all(a[1]>=.03 for a in bounds) else
                      'FAIL' if all(a[2]<.03 for a in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
