"""R469 independent stopping audit and registered paired intervals."""
import json
from pathlib import Path
import sys
import numpy as np

root = Path(sys.argv[1])
raw = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
assert len(raw)==384
arms = ['CF','DF','CB','DB','CQ','DQ']
pairs = [('CF','DF'),('CB','DB'),('CQ','DQ'),('CB','DF')]
units = []
for i in range(24):
    seed = 46901+i
    order = np.random.default_rng(seed+50000)
    rng = np.random.default_rng(seed+20000)
    seen = set(np.random.default_rng(seed+1000).uniform(1,[35,35,30],(4096,3))[:,0])
    with np.load(root/f'{seed}.npz') as f:
        widths = f['widths'].astype(int)
    assert widths.shape==(16,2,4096) and 1<=widths.min()<=widths.max()<=16
    costs = {arm:np.zeros((3,4)) for arm in arms}
    for b in range(16):
        row = raw[16*i+b]
        assert (row['seed'],row['block'])==(seed,b)
        assert len(row['trials'])==3
        x = rng.uniform(1,[35,35,30],(4096,3))
        seen.update(x[:,0])
        assert len(seen)==4096*(b+2)
        bits = rng.random((4096,80))<np.repeat(x[:,:2],[64,16],axis=1)/100
        ix = x[:,0]<x[:,1]
        bits[ix] = np.roll(bits[ix],16,axis=1)
        pos = bits.cumsum(axis=1)
        stop = ((pos>=2)|(np.arange(1,81)-pos>=79)).argmax(axis=1)+1
        work = {}
        for a,d in zip('CD',widths[b]):
            rounds = (stop+d-1)//d
            n = np.minimum(80,d*rounds)
            assert np.array_equal(pos[np.arange(len(x)),n-1]>=2,pos[:,-1]>=2)
            work[a] = (n+rounds*x[:,2]/10).sum()
        for r,trial in enumerate(row['trials']):
            assert list(trial)==order.permutation(arms).tolist()
            for arm in arms:
                a = arm[0]
                p,e,w = trial[arm]
                assert min(p,e,w)>0 and abs(w-work[a])<1e-6
                build = row['build'][r][a] if not b else 0
                costs[arm][r] += np.array([build,p,e,40000*w])/1e6
    totals = {arm:c.sum(axis=1) for arm,c in costs.items()}
    diffs = {a+'-'+b:float(np.median(totals[a]-totals[b])) for a,b in pairs}
    units.append(dict(seed=seed,stages={k:np.median(v,axis=0).tolist() for k,v in costs.items()},
                      contrasts=diffs))

ix = np.random.default_rng(46999).integers(24,size=(20000,24))
stats = {}
for k in diffs:
    v = np.array([u['contrasts'][k] for u in units])
    lo,hi = np.quantile(v[ix].mean(axis=1),[.00625,.99375])
    assert lo<hi
    stats[k] = dict(mean=v.mean(),lo=lo,hi=hi,positive=int(sum(v>0)),
                    status='PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN')
statuses = {v['status'] for v in stats.values()}
status = 'FAIL' if 'FAIL' in statuses else 'PASS' if statuses=={'PASS'} else 'UNCERTAIN'
stages = {k:np.mean([u['stages'][k] for u in units],axis=0).tolist() for k in arms}
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(status=status,stats=stats,stages=stages,units=units),indent=2),file=f)
