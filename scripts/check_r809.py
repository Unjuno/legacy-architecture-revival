"""Reconstruct tables and separate fixed-arm choices from dispatch latency."""
from collections import Counter
from r809 import (Path,sys,np,json,fit,stream,execute,choose,arms,replay,
                  sizes,fixed,tasks,validate)


def analyze(records,arms=arms,tasks=tasks,seed=809):
    x = np.array([r[1] for r in records])
    keys = np.array([r[0] for r in records])
    decisions = np.array([r[2] for r in records])
    assert x.shape==(1024,len(arms))
    assert np.array_equal(keys[:,0],np.repeat(np.arange(seed*100+1,seed*100+17),64))
    draws = np.random.default_rng(seed).integers(16,size=(10000,16))
    means = x.reshape(16,64,len(arms)).mean(1)[draws].mean(1)
    lo,hi = np.quantile(means[:,-1]/means[:,:-1].min(1),[.025,.975])
    slots = {}
    for d,n,h in tasks:
        for k in sizes:
            mask = (keys[:,[1,2,3,5]]==[d,n,h,k]).all(1)
            assert mask.sum()==32
            choices = []
            for column in decisions[mask].T:
                values = np.unique(column)
                choices.append(values[0] if len(values)==1 else 'varies')
            costs = x[mask,:3].mean(0)
            slots[f'{d}_{n}_{h}_{k}'] = dict(choices=dict(zip(arms[3:],choices)),
                fixed_us=dict(zip(fixed,costs)),best=fixed[costs.argmin()])
    projected = {}
    for i,m in enumerate(arms[3:]):
        if any(s['choices'][m]=='varies' for s in slots.values()):
            projected[m] = np.array([row[fixed.index(choice)] for row,choice in zip(x,decisions[:,i])])
            continue
        projected[m] = np.array([s['fixed_us'][s['choices'][m]] for s in slots.values()])
    diff = projected['direct']-projected['linear']
    return dict(status='PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN',
                ratio=x[:,-1].mean()/x[:,:-1].mean(0).min(),ci=[lo,hi],
                mean_us=dict(zip(arms,x.mean(0))),median_us=dict(zip(arms,np.median(x,0))),
                range_us=dict(zip(arms,[[min(a),max(a)] for a in x.T])),
                retrospective_us=np.mean([min(s['fixed_us'].values()) for s in slots.values()]),
                retrospective_counts=Counter(s['best'] for s in slots.values()),
                projected_us={m:y.mean() for m,y in projected.items()},
                direct_vs_linear_better_equal_worse=[int(sum(f(diff,0))) for f in
                                                     (np.less,np.equal,np.greater)],
                slots=slots)


if __name__=='__main__':
    root = Path(sys.argv[1])
    table = {(d,n,h):outputs for d,n,h,outputs in
             json.loads((root/'policy.json').read_text())['entries']}
    validate(table)
    records = replay(root,fit,stream,execute,choose,arms)
    result = analyze(records)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
