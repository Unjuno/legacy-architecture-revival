"""Audit immutable adjacency and per-batch caches, then bootstrap full sessions."""
from r820 import (Path,sys,json,stream,arms,counts,build,truth,verify_index,
                  filtered_incoming,densities)
from check_r798 import np,independent_collisions,independent_accepts


def verify(rows,source=stream,arms=arms,build=build):
    shares = []
    for r,(key,g,jobs) in zip(rows,source(),strict=True):
        assert r['key']==list(key) and r['jobs']==json.loads(json.dumps(jobs))
        assert len({json.dumps(j) for j in jobs})==16
        topology = [[v for _,_,v in edges] for edges in g.values()]
        if key[-1]=='thin':
            reference = topology,jobs
        assert reference==(topology,jobs)
        verify_index(g)
        shares.append(sum(map(len,filtered_incoming(g).values()))/(96*key[1]))
        runs = [build(g,m) for m in arms]
        for (o,q),expected in zip(jobs,r['expected'],strict=True):
            hits = independent_collisions(independent_accepts(g,o))
            labels = {(t,l) for t,_,_,l in hits}
            assert expected==truth(g,o,q)==[x in labels for x in q]
            assert all(run(o,q)==expected for run in runs)
    return np.array(shares)


def analyze(rows,shares,arms=arms,seed=820,threshold=.95,lengths=counts,controls=1):
    assert len(rows)==96
    ix = np.random.default_rng(seed).integers(16,size=(10000,16))
    report = {}
    for n in lengths:
        positives = np.array([np.mean(r['expected'][:n]) for r in rows])
        t = np.array([[r[str(n)][m] for m in arms] for r in rows])
        assert t.shape==(96,4,5,4) and (t>0).all()
        assert np.array_equal(t[:,:,:,0],t[:,:,:,1:].sum(3))
        times = np.median(t,axis=2)/1000
        report[n] = {}
        for name in (*densities,'all'):
            mask = [name=='all' or r['key'][-1]==name for r in rows]
            a = times[mask]
            draws = a.reshape(16,-1,4,4).mean(1)[ix].mean(1)
            baseline = a[:,0,0].mean()
            denom = draws[:,0,:]
            if controls==2:
                baseline = min(baseline,a[:,1,0].mean())
                denom = draws[np.arange(len(draws)),draws[:,:2,0].argmin(1)]
            ratios = draws[:,3,:]/denom
            report[n][name] = dict(usable=shares[mask].mean(),positive=positives[mask].mean(),
                mean_us=dict(zip(arms,a.mean(0).tolist())),
                median_us=dict(zip(arms,np.median(a[:,:,0],axis=0).tolist())),
                range_us=dict(zip(arms,[[min(x),max(x)] for x in a[:,:,0].T])),
                ratio=a[:,3,0].mean()/baseline,
                ci=np.quantile(ratios[:,0],[.025,.975]).tolist(),
                phase_ci=np.quantile(ratios[:,1:],[.025,.975],axis=0).T.tolist())
    lo,hi = report[16]['all']['ci']
    report['status'] = 'PASS' if hi<=threshold else 'FAIL' if lo>threshold else 'UNCERTAIN'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    result = analyze(rows,verify(rows))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
