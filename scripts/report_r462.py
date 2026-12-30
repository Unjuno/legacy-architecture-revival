"""Paired comparisons of full modeled time by regional mix, in ns."""
from pathlib import Path
import json
import sys
import numpy as np
from mix462 import mixtures, COUNTS, N
from leaf457 import select

root = Path(sys.argv[1])
checks = list(map(json.loads,(root/'parity.jsonl').read_text().splitlines()))
assert checks==[[s,True] for s in [*range(45651,45683),*range(45801,45825)]]
rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
rec = {(s,r,k,a):v for s,r,k,a,*v in rows}
assert len(rows)==len(rec)==432
units = []
for seed in range(46201,46225):
    unit = dict(seed=seed)
    with np.load(root/f'{seed}.npz') as data:
        lines = (root/f'{seed}A.txt').read_text().splitlines()
        reference,_ = select(lines,data['z'],data['y'])
        assert reference['U']==(root/f'{seed}U.txt').read_text().splitlines()
        previous = None
        for k,x,tape in mixtures(seed):
            mask = x[:,0]<=3
            assert len(x)==N and mask.sum()==k
            assert not np.isin(x[:,0],data['z'][:,0]).any()
            if previous is not None:
                old,low,noise = previous
                assert np.all(~low|mask)
                assert np.array_equal(old[:,1:],x[:,1:])
                same = low==mask
                assert np.array_equal(old[same],x[same])
                assert np.array_equal(noise[same],tape[same])
            previous = x,mask,tape
            result = {}
            base = data[f'A{k}expected']
            other = base.copy()
            other[mask] = data[f'U{k}expected']
            oldtrace = data[f'A{k}trace']
            for a in 'AU':
                trace = data[f'{a}{k}trace']
                n,r,y = trace.T
                assert np.array_equal(trace[~mask],oldtrace[~mask])
                assert np.array_equal(y,tape.sum(axis=1)>=2)
                pos = np.sum(tape*(np.arange(80)<n[:,None]),axis=1)
                assert np.all((r>0)&(r<=n)&(n<=80))
                assert np.all(np.where(y,pos>=2,n-pos>=79))
                cpu = []
                for rep in range(3):
                    v = rec[seed,rep,k,a]
                    assert v[-1]==rec[seed,0,k,a][-1]
                    assert v[:5]==rec[seed,rep,COUNTS[0],'A'][:5]
                    assert v[5:7]==rec[seed,rep,COUNTS[0],a][5:7]
                    assert v[6]==rec[seed,rep,k,'A'][6]
                    cpu.append(sum(v[:3])+v[5]+v[7]+v[8]+(v[4] if a=='U' else 0))
                result[a] = dict(cpu=cpu,expected=(base if a=='A' else other).sum(),
                                 actual=n.sum()+np.dot(x[:,2],r)/10)
            for name in ('expected','actual'):
                total = {a:np.array(result[a]['cpu'])+40000*result[a][name] for a in 'AU'}
                d = total['A']-total['U']
                delta = result['A'][name]-result['U'][name]
                assert np.max(abs(d-40000*delta-np.subtract(result['A']['cpu'],result['U']['cpu'])))<.01
                result[name] = dict(saving=np.median(d),work=delta,
                                    fraction=np.median(d/total['A']))
            unit[str(k)] = result
    units.append(unit)
out = dict(units=units)
ix = np.random.default_rng(46299).integers(24,size=(20000,24))
for name in ('expected','actual'):
    values = {str(k):np.array([g[str(k)][name]['saving'] for g in units]) for k in COUNTS}
    values['increase'] = values['24000']-values['1600']
    out[name] = {}
    for key,v in values.items():
        lo,hi = np.quantile(v[ix].mean(axis=1),[.003125,.996875])
        assert lo<hi
        status = 'PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN'
        out[name][key] = dict(mean=v.mean(),wins=int((v>0).sum()),ci=[lo,hi],status=status)
with (root/'summary.json').open('x') as f:
    print(json.dumps(out,indent=2),file=f)
