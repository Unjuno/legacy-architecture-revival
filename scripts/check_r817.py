"""Independent collision replay, matched seed ratios and allocation checks."""
from r817 import (Path,sys,np,json,frozen,stream,execute,choose,arms,replay,
                  verify_index)


def analyze(root,source,table,runner,chooser,methods,seed,controls,threshold,*,memory=False,size_count=1):
    records = replay(root,table,source,runner,chooser,methods)
    keys = np.array([r[0] for r in records])
    x = np.array([r[1] for r in records])
    assert x.shape==(1024*size_count,len(methods))
    assert np.array_equal(keys[:,0],np.repeat(np.arange(seed*100+1,seed*100+17),64*size_count))
    ix = np.random.default_rng(seed).integers(16,size=(10000,16))
    means = x.reshape(16,64*size_count,-1).mean(1)[ix].mean(1)
    indices = [methods.index(m) for m in controls]
    ratios = means[:,-1]/means[:,indices].min(1)
    bounds = [.0125,.9875] if memory else [.025,.975]
    lo,hi = np.quantile(ratios,bounds)
    allocation = list(map(json.loads,(root/'allocation.jsonl').read_text().splitlines()))
    for r,(key,g,_,_) in zip(allocation,source(),strict=True):
        assert r['key']==list(key) and all(r[m]>0 for m in methods)
        verify_index(g)
    a = np.array([[r[m] for m in methods] for r in allocation])
    report = dict(status='PASS' if hi<=threshold else 'FAIL' if lo>threshold else 'UNCERTAIN',
                ratio=x[:,-1].mean()/x[:,indices].mean(0).min(),ci=[lo,hi],
                mean_us=dict(zip(methods,x.mean(0))),median_us=dict(zip(methods,np.median(x,0))),
                range_us=dict(zip(methods,[[min(t),max(t)] for t in x.T])),
                prefix_us={int(k):dict(zip(methods,x[keys[:,-1]==k].mean(0)))
                           for k in np.unique(keys[:,-1])},
                mean_peak_bytes=dict(zip(methods,a.mean(0))),
                max_peak_bytes=dict(zip(methods,a.max(0).tolist())))

    if memory:
        assert len(indices)==1
        m = a.reshape(16,16*size_count,-1).mean(1)[ix].mean(1)
        low,high = np.quantile(m[:,-1]/m[:,indices[0]],bounds)
        report['memory_ratio'] = a[:,-1].mean()/a[:,indices[0]].mean()
        report['memory_ci'] = [low,high]
        if low>1 or lo>threshold:
            report['status'] = 'FAIL'
        elif high<=1 and hi<=threshold:
            report['status'] = 'PASS'
        else:
            report['status'] = 'UNCERTAIN'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = analyze(root,stream,frozen,execute,choose,arms,817,arms[:4],.9)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
