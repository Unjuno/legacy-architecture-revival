"""Independent collision replay, matched seed ratios and allocation checks."""
from r817 import (Path,sys,np,json,frozen,stream,execute,choose,arms,replay,
                  verify_index)


def analyze(root,source,table,runner,chooser,methods,seed,controls,threshold):
    records = replay(root,table,source,runner,chooser,methods)
    keys = np.array([r[0] for r in records])
    x = np.array([r[1] for r in records])
    assert x.shape==(1024,len(methods))
    assert np.array_equal(keys[:,0],np.repeat(np.arange(seed*100+1,seed*100+17),64))
    ix = np.random.default_rng(seed).integers(16,size=(10000,16))
    means = x.reshape(16,64,-1).mean(1)[ix].mean(1)
    indices = [methods.index(m) for m in controls]
    ratios = means[:,-1]/means[:,indices].min(1)
    lo,hi = np.quantile(ratios,[.025,.975])
    allocation = list(map(json.loads,(root/'allocation.jsonl').read_text().splitlines()))
    for r,(key,g,_,_) in zip(allocation,source(),strict=True):
        assert r['key']==list(key) and all(r[m]>0 for m in methods)
        verify_index(g)
    a = np.array([[r[m] for m in methods] for r in allocation])
    return dict(status='PASS' if hi<=threshold else 'FAIL' if lo>threshold else 'UNCERTAIN',
                ratio=x[:,-1].mean()/x[:,indices].mean(0).min(),ci=[lo,hi],
                mean_us=dict(zip(methods,x.mean(0))),median_us=dict(zip(methods,np.median(x,0))),
                range_us=dict(zip(methods,[[min(t),max(t)] for t in x.T])),
                prefix_us={int(k):dict(zip(methods,x[keys[:,-1]==k].mean(0)))
                           for k in np.unique(keys[:,-1])},
                mean_peak_bytes=dict(zip(methods,a.mean(0))),
                max_peak_bytes=dict(zip(methods,a.max(0).tolist())))


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = analyze(root,stream,frozen,execute,choose,arms,817,arms[:4],.9)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
