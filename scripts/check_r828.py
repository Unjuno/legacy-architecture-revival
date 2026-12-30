"""Verify projected buckets and compute session-cluster intervals."""
from r828 import Path,sys,json,arms,cases,builder
from check_r820 import np,truth,independent_collisions,independent_accepts,filtered_incoming
from experiments.faustus_minimal.column_queries import compile_columns,immutable_columns


def projection(g,methods):
    assert set(g)==set(range(len(g)))
    expected = filtered_incoming(g)
    for m in methods:
        channels,_ = compile_columns(g,True,True) if m=='list' else immutable_columns(g,m)
        actual = {(v,link,inv):list(values) for inv,group in zip((False,True),channels)
                  for link,col in group.items() for v,values in enumerate(col) if values}
        assert actual==expected


def verify(root,source,methods,build):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    peaks = list(map(json.loads,(root/'peaks.jsonl').read_text().splitlines()))
    for row,p,(key,g,jobs) in zip(rows,peaks,source(),strict=True):
        assert row['key']==p['key']==list(key)
        assert row['jobs']==json.loads(json.dumps(jobs))
        projection(g,methods)
        runs = [build(g,m) for m in methods]
        for (o,q),expected in zip(jobs,row['expected'],strict=True):
            hits = independent_collisions(independent_accepts(g,o))
            labels = {(t,l) for t,_,_,l in hits}
            assert expected==truth(g,o,q)==[x in labels for x in q]
            assert all(run(o,q)==expected for run in runs)
    t = np.array([[r['16'][m] for m in methods] for r in rows])
    assert t.shape==(len(rows),len(methods),5,4) and (t>0).all()
    assert np.array_equal(t[:,:,:,0],t[:,:,:,1:].sum(3))
    y = np.array([[p[m] for m in methods] for p in peaks])
    assert (y>0).all() and (y[:,:,2]>=y[:,:,:2].max(2)).all()
    return np.array([r['key'][0] for r in rows]),np.median(t,axis=2)/1000,y


def analyze(seeds,t,y,seed,methods,thresholds=(1.05,.80)):
    assert np.array_equal(seeds,np.repeat(np.arange(seed*100+1,seed*100+17),len(t)//16))
    ix = np.random.default_rng(seed).integers(16,size=(10000,16))
    result = dict(mean_us=dict(zip(methods,t.mean(0).tolist())),
                  median_us=dict(zip(methods,np.median(t[:,:,0],0).tolist())),
                  range_us=dict(zip(methods,[[min(x),max(x)] for x in t[:,:,0].T])),
                  mean_bytes=dict(zip(methods,y.mean(0).tolist())),
                  max_peak_bytes=dict(zip(methods,y[:,:,2].max(0).tolist())))
    passed,failed = True,False
    for name,x,threshold in zip(('time','peak'),(t[:,:,0],y[:,:,2]),thresholds):
        a = x.reshape(16,-1,len(methods)).mean(1)[ix].mean(1)
        lo,hi = np.quantile(a[:,-1]/a[:,0],[.0125,.9875])
        result[name] = dict(ratio=x[:,-1].mean()/x[:,0].mean(),ci=[lo,hi])
        passed &= hi<=threshold
        failed |= lo>threshold
    result['status'] = 'PASS' if passed else 'FAIL' if failed else 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = analyze(*verify(root,cases,arms,builder),828,arms)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
