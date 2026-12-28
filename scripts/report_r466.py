"""Separate recurrence and full-tape audit, followed by paired contrasts."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(rows)==48
arms = 'OSFDHR'
for i,g in enumerate(rows):
    if i%2==0:
        rng = np.random.default_rng(46601+i//2)
    seed,dist = g['seed'],g['dist']
    assert seed==46601+i//2 and dist==('rare' if i%2 else 'uniform')
    x = rng.uniform(1,[3 if i%2 else 35,35,30],(4096,3))
    rates = np.repeat(x[:,:2],[64,16],axis=1)/100
    bits = rng.random(rates.shape)<rates
    for _ in range(3):
        rng.permutation(6)
    w = x[:,2]/10
    with np.load(root/f'{seed}-{dist}.npz') as widths:
        for sorted_order in (False,True):
            if sorted_order:
                ix = x[:,0]<x[:,1]
                rates[ix] = np.roll(rates[ix],16,axis=1)
                bits[ix] = np.roll(bits[ix],16,axis=1)
            pos = bits.cumsum(axis=1)
            end = ((pos>=2)|(np.arange(1,81)-pos>=79)).argmax(axis=1)+1
            z = np.ones(len(x))
            one = np.zeros(len(x))
            live = []
            for j,p in enumerate(rates.T):
                live.append(one+z if j<79 else one)
                one,z = one*(1-p)+z*p,z*(1-p)
            if sorted_order:
                assert abs(sum(t.sum() for t in live[:-1])+w.sum()-g['floor'])<1e-6
            scores = np.array([sum(live[j]*(min(d,80-j)+w) for j in range(0,80,d))
                               for d in range(1,17)])
            for a in ('SFDHR' if sorted_order else 'O'):
                d = widths[a]
                r = (end+d-1)//d
                work = (np.minimum(r*d,80)+r*w).sum()
                assert abs(work-g[a]['work'])<1e-6
                chosen = scores[d-1,np.arange(len(x))]
                assert abs(chosen.sum()-g[a]['expected'])<1e-6
                if a in 'OS':
                    assert np.all(chosen<=scores.min(axis=0)+1e-10)

ix = np.random.default_rng(46699).integers(24,size=(20000,24))
out = {}
for i,dist in enumerate(['uniform','rare']):
    gs = rows[i::2]
    report = out[dist] = {}
    time,total = {},{}
    for a in arms:
        work = np.array([g[a]['work'] for g in gs])
        time[a] = np.array([np.median(np.array(g[a]['ns'])+
                          (np.array(g['fit_ns']) if a in 'DH' else 0)) for g in gs])/1e6
        total[a] = time[a]+.04*work
        report[a] = dict(ms=time[a].mean(),total_ms=total[a].mean(),
                         work=work.mean(),expected=np.mean([g[a]['expected'] for g in gs]))
    ceilings = [g['S']['expected']/g['floor'] for g in gs]
    report['max_ceiling'] = max(ceilings)
    report['fit_ms'] = np.mean([np.median(g['fit_ns']) for g in gs])/1e6
    for name,v in dict(order=.9*total['O']-total['S'],quality=1.01*total['S']-total['D'],
                       speed=time['S']-2*time['D']).items():
        lo,hi = np.quantile(v[ix].mean(axis=1),[1/240,239/240])
        assert lo<hi
        report[name] = dict(mean_ms=v.mean(),ci_ms=[lo,hi],
                            status='PASS' if lo>=0 else 'FAIL' if hi<0 else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
