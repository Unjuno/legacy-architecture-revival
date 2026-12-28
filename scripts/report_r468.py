"""Check R468 order, costs and cancellation before paired inference."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
raw = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
prior = {(g['seed'],g['block']):g for g in map(json.loads,
         Path('results/r467/runs.jsonl').read_text().splitlines()) if g['reuse']}
assert len(raw)==len(prior)==384
arms = ['CF','DF','CB','DB','CK','DK']
units = []
for i in range(24):
    seed = 46601+i
    rng = np.random.default_rng(seed+50000)
    costs = {arm:np.zeros((3,4)) for arm in arms}
    for b in range(16):
        row = raw[16*i+b]
        assert (row['seed'],row['block'])==(seed,b)
        assert len(row['trials'])==3
        for r,trial in enumerate(row['trials']):
            assert list(trial)==rng.permutation(arms).tolist()
            for arm in arms:
                a = arm[0]
                p,e,w = trial[arm]
                assert min(p,e,w)>0 and w==prior[seed,b]['trials'][r][a][2]
                build = row['build'][r][a] if b==0 else 0
                costs[arm][r] += np.array([build,p,e,40000*w])/1e6
    totals = {arm:c.sum(axis=1) for arm,c in costs.items()}
    contrasts = {m:totals['C'+m]-totals['D'+m] for m in 'FBK'}
    for m in 'FB':
        delta = contrasts[m]-contrasts['K']
        def saved(a):
            return (costs[a+m][:,1:3]-costs[a+'K'][:,1:3]).sum(axis=1)
        np.testing.assert_allclose(delta,saved('C')-saved('D'),rtol=0,atol=1e-8)
        contrasts[m+'K'] = delta
    units.append(dict(seed=seed,stages={k:np.median(v,axis=0).tolist() for k,v in costs.items()},
                      contrasts={k:float(np.median(v)) for k,v in contrasts.items()}))

ix = np.random.default_rng(46899).integers(24,size=(20000,24))
stats = {}
for k in contrasts:
    values = np.array([u['contrasts'][k] for u in units])
    lo,hi = np.quantile(values[ix].mean(axis=1),[.005,.995])
    assert lo<hi
    stats[k] = dict(mean=values.mean(),lo=lo,hi=hi,positive=int(sum(values>0)))

status = {}
for m in 'FB':
    pos = [stats[m],stats[m+'K']]
    if min(v['lo'] for v in pos)>0 and stats['K']['hi']<0:
        status[m] = 'PASS'
    elif min(v['hi'] for v in pos)<=0 or stats['K']['lo']>=0:
        status[m] = 'FAIL'
    else:
        status[m] = 'UNCERTAIN'
stages = {k:np.mean([u['stages'][k] for u in units],axis=0).tolist() for k in arms}
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(status=status,stats=stats,stages=stages,units=units),indent=2),file=f)
