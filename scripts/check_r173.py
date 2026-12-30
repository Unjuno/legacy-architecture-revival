"""Finite differences and independent trajectory replay for R173."""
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
for seed in range(17301,17304):
    rows = list(map(json.loads,(root/f'{seed}.jsonl').read_text().splitlines()))
    prior = list(map(json.loads,Path(f'results/r170/{seed-300}.jsonl').read_text().splitlines()))
    assert len(rows)==len(prior)==256
    stats = report[seed] = {}
    gold = []
    for i,(r,p) in enumerate(zip(rows,prior)):
        key = seed*1000+i
        assert key==r['key'] and r['target']==p['target'] and r['chosen']==p['F']['chosen']
        rng = random.Random(key)
        bits = np.array([int(ch=='b') for ch in rng.choices('ab',k=4160)]).reshape(64,65)
        orders = ['DNH','DHN','NDH','NHD','HDN','HND']
        rng.shuffle(orders)
        assert ''.join(orders)==''.join(a for a,_,_ in r['samples'])
        w = np.array(r['weights'],np.float32)
        trans = w[:32].reshape(2,4,4)
        assert np.all((0<=w)&(w<=1)) and np.allclose(trans.sum(2),1)
        h = np.zeros((64,4),np.float32)
        h[:,0] = 1
        for bit in bits.T:
            h = pair_sum(trans[bit]*h[:,:,None])
        assert ((pair_sum(h*w[32:])>=.5).astype(int).tolist()==r['outputs']['N'])
        t = [int(trans[j%2,j//2].argmax()) for j in range(8)]
        a = int((w[32:]>=.5)@np.array([1,2,4,8]))
        assert r['hard']==t+[a]
        assert run(t,a,bits).tolist()==r['outputs']['H']
        assert run(*cat[r['chosen']][:2],bits).tolist()==r['outputs']['D']
        gold.append(run(*cat[r['target']][:2],bits))
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    def limits(v):
        return np.quantile(v,[.0125,.9875]).tolist()
    elapsed,acc = {},{}
    fit = rows[0]['batch_fit_ns']/256
    common = np.mean([s[0] for p in prior for s in p['F']['samples']])
    stats.update(amortized_fit_ns=fit,shared_ns=common,mse=np.mean([r['mse'] for r in rows]))
    for arm in 'DNH':
        samples = np.array([[(t,c) for k,t,c in r['samples'] if k==arm] for r in rows])/16
        assert samples.shape==(256,6,2) and samples.min()>0
        elapsed[arm] = samples[:,:,0].mean(1)
        acc[arm] = (np.array([r['outputs'][arm] for r in rows])==gold).mean(1)
        build = np.mean([r['d_ns'] if arm=='D' else fit+(r['h_ns'] if arm=='H' else 0) for r in rows])
        stats[arm] = dict(accuracy=acc[arm].mean(),ns=samples.mean(axis=(0,1)).tolist(),
                          wall_range=np.quantile(samples[:,:,0],[0,.5,1]).tolist(),
                          strings_per_s=64e9/elapsed[arm].mean(),offline_ns=build,
                          projected_ms=[(common+build+n*elapsed[arm].mean())/1e6 for n in (1,100,10000)])
    for a,b in ('DN','DH','HN'):
        diff = acc[a]-acc[b]
        x,y = elapsed[a],elapsed[b]
        stats[a+b] = dict(delta=[diff.mean(),*limits(diff[ix].mean(1))],
                           ratio=[x.mean()/y.mean(),*limits(x[ix].sum(1)/y[ix].sum(1))])
    bounds.append(stats['DN'])
report['decision'] = ('PASS' if all(b['delta'][1]>=-.01 and b['ratio'][2]<=.5 for b in bounds)
                      else 'FAIL' if all(b['delta'][2]<-.01 for b in bounds) or
                      all(b['ratio'][1]>.5 for b in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
