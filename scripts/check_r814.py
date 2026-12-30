"""Audit query alignment and reconstruct decision costs under common timings."""
from r814 import Path,sys,json,np,fit,stream,execute,choose,replay,arms,fixed,sizes,vertices,tasks


def analyze(root,records,methods,seed):
    keys = np.array([r[0] for r in records])
    x = np.array([r[1] for r in records])
    decisions = np.array([r[2] for r in records])
    assert x.shape==(2048,len(methods))
    assert np.array_equal(keys[:,0],np.repeat(np.arange(100*seed+1,100*seed+17),128))
    schedules = {}
    for row in map(json.loads,(root/'runs.jsonl').read_text().splitlines()):
        labels = [l for _,l in row['queries']]
        assert schedules.setdefault(tuple(row['key'][:-1]),labels)==labels
    assert len(schedules)==256
    draws = np.random.default_rng(seed).integers(16,size=(10000,16))
    times = x.reshape(16,128,-1).mean(1)[draws].mean(1)
    lo,hi = np.quantile(times[:,-1]/times[:,:-1].min(1),[.025,.975])
    report = dict(status='PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN',
                  ratio=x[:,-1].mean()/x[:,:-1].mean(0).min(),ci=[lo,hi],
                  mean_us=dict(zip(methods,x.mean(0))),median_us=dict(zip(methods,np.median(x,0))),
                  range_us=dict(zip(methods,[[min(t),max(t)] for t in x.T])))
    slots = {}
    for v in vertices:
        report[v] = dict(zip(methods,x[keys[:,5]==v].mean(0)))
        for d,n,b in tasks:
            for k in sizes:
                mask = (keys[:,[1,2,3,5,6]]==[d,n,b,v,k]).all(1)
                assert mask.sum()==32
                picks = np.unique(decisions[mask],axis=0).reshape(len(methods)-3)
                costs = dict(zip(fixed,x[mask,:3].mean(0)))
                slots[f'{v}_{d}_{n}_{b}_{k}'] = dict(choices=dict(zip(methods[3:],picks)),
                    fixed_us=costs,best=min(costs,key=costs.get))
    report['hindsight_us'] = np.mean([min(s['fixed_us'].values()) for s in slots.values()])
    report['projected_us'] = {m:np.mean([s['fixed_us'][s['choices'][m]] for s in slots.values()])
                              for m in methods[3:]}
    report['changed'] = {m:int(sum(decisions[:,i]!=decisions[:,-1]))
                         for i,m in enumerate(methods[3:-1])}
    report['slots'] = slots
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    records = replay(root,fit,stream,execute,choose,arms)
    result = analyze(root,records,arms,814)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
