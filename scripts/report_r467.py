"""Independently reconstruct stopping counts from all saved R467 widths."""
import json
from pathlib import Path
import sys
import numpy as np
from r467 import blocks

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
index = {(v['seed'],v['reuse'],v['block']):v for v in rows}
assert len(rows)==len(index)==768
units = []
for seed in range(46601,46625):
    unit = dict(seed=seed)
    train = np.random.default_rng(seed+1000).uniform(1,[35,35,30],(4096,3))
    seen = set(train[:,0])
    for reuse in (False,True):
        with np.load(root/f'{seed}-{int(reuse)}.npz') as f:
            widths = f['widths'].astype(int)
        assert widths.shape==(16,2,4096) and 1<=widths.min()<=widths.max()<=16
        costs = np.zeros((3,3,4))
        for b,(x,tape,keys) in enumerate(blocks(seed,reuse)):
            fresh = x[:,0] if keys is None else x[2048:,0]
            assert not seen.intersection(fresh) and len(set(fresh))==len(fresh)
            seen.update(fresh)
            if keys is not None:
                assert np.array_equal(widths[b,:,:2048],widths[0][:,keys])
            row = index[seed,reuse,b]
            assert len(row['trials'])==3
            flip = x[:,0]<x[:,1]
            tape[flip] = np.roll(tape[flip],16,axis=1)
            pos = tape.cumsum(axis=1)
            stop = ((pos>=2)|(np.arange(1,81)-pos>=79)).argmax(axis=1)+1
            for ai,a in enumerate('SCD'):
                d = widths[b,int(a=='D')]
                rounds = (stop+d-1)//d
                read = np.minimum(80,d*rounds)
                work = (read+rounds*x[:,2]/10).sum()
                assert np.array_equal(pos[np.arange(len(x)),read-1]>=2,pos[:,-1]>=2)
                for rep,trial in enumerate(row['trials']):
                    plan,execute,w = trial[a]
                    assert abs(work-w)<1e-6 and min(plan,execute)>0
                    build = row['build'][rep][a] if not b else 0
                    costs[ai,rep] += np.array([build,plan,execute,w*40000])/1e6
            if b in (3,15):
                key = ('slots' if reuse else 'fresh')+str(b+1)
                totals = costs.sum(axis=2)
                result = unit[key] = {}
                for ai,a in enumerate('SCD'):
                    result[a] = dict(stages=np.median(costs[ai],axis=0).tolist(),
                                     ms=float(np.median(totals[ai])),
                                     savings=float(np.median(totals[ai]-totals[2])))
    units.append(unit)

ix = np.random.default_rng(46799).integers(24,size=(20000,24))
summary = {}
for key in ('fresh4','fresh16','slots4','slots16'):
    group = summary[key] = {}
    for a in 'SCD':
        records = [u[key][a] for u in units]
        group[a] = dict(ms=np.mean([v['ms'] for v in records]),
                        stages=np.mean([v['stages'] for v in records],axis=0).tolist())
        if a!='D':
            v = np.array([r['savings'] for r in records])
            lo,hi = np.quantile(v[ix].mean(axis=1),[.003125,.996875])
            assert lo<hi
            group[a].update(savings=v.mean(),ci=[lo,hi],wins=int(sum(v>0)))
    intervals = [group[a]['ci'] for a in 'SC']
    group['status'] = ('PASS' if min(t[0] for t in intervals)>0 else
                       'FAIL' if min(t[1] for t in intervals)<=0 else 'UNCERTAIN')
with (root/'summary.json').open('x') as f:
    print(json.dumps(dict(summary=summary,units=units),indent=2),file=f)
