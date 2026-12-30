"""Independent answer replay, capacity audit, and seed paired comparisons."""
from r824 import Path,sys,json,fit,factory,arms,cases,compile_bounded,acquire
from check_r820 import np,truth,independent_collisions,independent_accepts


def verify(root,source,cap,methods,mask_builder=None):
    decisions,cells = fit()
    training = json.loads((root/'training.json').read_text())
    assert training['rows']==[[*k,*cells[k],v] for k,v in decisions.items()]
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    peaks = list(map(json.loads,(root/'peaks.jsonl').read_text().splitlines()))
    audits = []
    for r,p,(key,g,jobs) in zip(rows,peaks,source(),strict=True):
        assert r['key']==p['key']==list(key)
        assert r['jobs']==json.loads(json.dumps(jobs))
        assert len({(tuple(sorted(o.values())),t,l) for o,q in jobs for t,l in q})==96
        assert len({t for _,q in jobs for t,_ in q})==96-12*key[-1]
        assert all(p[m]>0 for m in methods)
        expected = []
        for o,q in jobs:
            hits = independent_collisions(independent_accepts(g,o))
            labels = {(t,l) for t,_,_,l in hits}
            expected.append([x in labels for x in q])
            assert expected[-1]==truth(g,o,q)
        assert r['expected']==expected
        stats = {}
        for m in methods:
            if m=='fifo':
                audit = []
                run = mask_builder(g,audit)
            elif m in ('early','unlimited'):
                run = factory(decisions)(g,m)
            else:
                audit = []
                run = compile_bounded(g,acquire(),cap,m,decisions,audit)
            assert [run(o,q) for o,q in jobs]==expected
            if m=='fifo':
                hit,evict,size = np.asarray(audit).T
                assert max(size)<=2*cap and len(size)-sum(hit)-sum(evict)==size[-1]
                stats[m] = [int(sum(hit)),int(sum(evict)),int(max(size))]
            elif m not in ('early','unlimited'):
                hit,evict,size,stored = np.asarray(audit).T
                assert len(size)==96 and max(size)<=cap
                assert sum(stored)-sum(hit)-sum(evict)==size[-1]
                stats[m] = [int(sum(hit)),int(sum(evict)),int(max(size))]
        audits.append(stats)
    return rows,peaks,audits


def analyze(rows,peaks,audits,methods,seed,bounds=(.025,.975)):
    assert len(rows)==128
    assert np.array_equal([r['key'][0] for r in rows],np.repeat(np.arange(seed*100+1,seed*100+17),8))
    raw = np.array([[r['16'][m] for m in methods] for r in rows])
    assert raw.shape==(128,len(methods),5,4) and (raw>0).all()
    assert np.array_equal(raw[:,:,:,0],raw[:,:,:,1:].sum(3))
    t = np.median(raw[:,:,:,0],axis=2)/1000
    ix = np.random.default_rng(seed).integers(16,size=(10000,16))
    controls = [i for i,m in enumerate(methods[:-1]) if m!='unlimited']
    result = {}
    for hot in (0,2,4,6,'all'):
        keep = [hot=='all' or r['key'][-1]==hot for r in rows]
        a = t[keep]
        draws = a.reshape(16,-1,len(methods)).mean(1)[ix].mean(1)
        ratios = draws[:,-1]/draws[:,controls].min(1)
        result[hot] = dict(ratio=a[:,-1].mean()/a[:,controls].mean(0).min(),
            ci=np.quantile(ratios,bounds).tolist(),
            mean_us=dict(zip(methods,a.mean(0))),median_us=dict(zip(methods,np.median(a,0))),
            range_us=dict(zip(methods,[[min(x),max(x)] for x in a.T])),
            mean_peak_bytes={m:np.mean([r[m] for r,k in zip(peaks,keep) if k]) for m in methods},
            hits_evictions_peak={m:np.mean([r[m] for r,k in zip(audits,keep) if k],axis=0).tolist()
                                 for m in audits[0]})
    lo,hi = result['all']['ci']
    result['status'] = 'PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = analyze(*verify(root,cases,12,arms),arms,824)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
