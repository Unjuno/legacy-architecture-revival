"""Clustered latency contrasts for origin and target shifts."""
from check_r802 import replay,np,json
from r804 import Path,sys,arms,fit,stream,choose,execute


def summarize(records,methods,seed,gate):
    a = np.array([r[1] for r in records])
    keys = np.array([r[0] for r in records])
    assert a.shape==(1024,len(methods))
    assert np.array_equal(keys[:,0],np.repeat(np.arange(seed*100+1,seed*100+17),64))
    means = a.reshape(16,64,-1).mean(1)
    ix = np.random.default_rng(seed).integers(16,size=(10000,16))
    draws = means[ix].mean(1)
    lo,hi = np.quantile(draws[:,-1]/draws[:,:-1].min(1),[.025,.975])
    status = 'PASS' if hi<=gate else 'FAIL' if lo>gate else 'UNCERTAIN'
    strata = {}
    for h in (0,1):
        for t in (0,1):
            mask = (keys[:,3:5]==[h,t]).all(1)
            assert mask.sum()==256
            strata[f'{h}_{t}'] = dict(zip(methods,a[mask].mean(0)))
    return dict(status=status,ratio=a[:,-1].mean()/a[:,:-1].mean(0).min(),ci=[lo,hi],
                mean_us=dict(zip(methods,a.mean(0))),median_us=dict(zip(methods,np.median(a,0))),
                range_us=dict(zip(methods,[[min(x),max(x)] for x in a.T])),
                strata=strata,case_min_us=a[:,:3].min(1).mean())


if __name__=='__main__':
    root = Path(sys.argv[1])
    records = replay(root,fit,stream,execute,choose,arms)
    result = summarize(records,arms,804,1.05)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
