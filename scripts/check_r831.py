"""Paired fan-in contrasts and structural checks outside the timing loop."""
from r831 import Path,sys,json,cases,builder,arms
from check_r828 import verify,np,filtered_incoming


def inspect_panel(root,source,methods,seed,levels):
    seeds,t,y = verify(root,source,methods,builder)
    assert np.array_equal(seeds,np.repeat(np.arange(seed*100+1,seed*100+17),2*len(levels)))
    lengths = []
    for i,(key,g,jobs) in enumerate(source()):
        assert key[-1]==levels[i%len(levels)]
        edges = [(u,l,inv,v) for u,neighbors in g.items() for l,inv,v in neighbors]
        hub, = {v for _,q in jobs for v,label in q if label=='Reference Resolution'}
        if i%len(levels)==0:
            reference = jobs
        else:
            assert reference==jobs
            for a,b in zip(prior,edges,strict=True):
                assert a==b or (a[:3]==b[:3] and b[3]==hub)
        prior = edges
        buckets = list(map(len,filtered_incoming(g).values()))
        lengths.append([len(buckets),max(buckets),sum(k*(k-1)//2 for k in buckets)])
    return t,y,np.array(lengths)


def describe(t,y,l,methods):
    return dict(mean_us=dict(zip(methods,t.mean(0).tolist())),
                median_us=dict(zip(methods,np.median(t[:,:,0],0).tolist())),
                range_us=dict(zip(methods,[[min(x),max(x)] for x in t[:,:,0].T])),
                mean_bytes=dict(zip(methods,y.mean(0).tolist())),
                max_peak_bytes=dict(zip(methods,y[:,:,2].max(0).tolist())),
                bucket_stats=l.mean(0).tolist())


def check(root):
    levels = (0,25,75)
    t,y,l = inspect_panel(root,cases,arms,831,levels)
    ix = np.random.default_rng(831).integers(16,size=(10000,16))
    result = {}
    for i,level in enumerate(levels):
        x = t[i::3]
        a = x[:,:,1].reshape(16,2,3).mean(1)[ix].mean(1)
        lo,hi = np.quantile(a[:,1]/a[:,2],[.025,.975])
        result[level] = dict(**describe(x,y[i::3],l[i::3],arms),
                             ratio=x[:,1,1].mean()/x[:,2,1].mean(),ci=[lo,hi])
    result['status'] = 'PASS' if lo>=1.2 else 'FAIL' if hi<1.2 else 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
