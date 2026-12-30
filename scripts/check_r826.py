"""Validate capacity events and paired noninferiority with a memory margin."""
from r826 import Path,sys,json,arms,builder,cases
from check_r820 import np,truth,independent_collisions,independent_accepts


def check(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    peaks = list(map(json.loads,(root/'peaks.jsonl').read_text().splitlines()))
    audit = []
    for row,p,(key,g,jobs) in zip(rows,peaks,cases(),strict=True):
        assert row['key']==p['key']==list(key)
        assert row['jobs']==json.loads(json.dumps(jobs))
        assert len({(tuple(sorted(o.values())),t,l) for o,q in jobs for t,l in q})==96
        assert len({t for _,q in jobs for t,_ in q})==96-12*key[-1]
        for (o,q),expected in zip(jobs,row['expected'],strict=True):
            hits = independent_collisions(independent_accepts(g,o))
            labels = {(t,l) for t,_,_,l in hits}
            assert expected==truth(g,o,q)==[x in labels for x in q]
        stats = {}
        for m in arms:
            events = []
            run = builder(g,m,events)
            assert [run(o,q) for o,q in jobs]==row['expected']
            if m!='early':
                hit,evict,size = np.asarray(events).T
                assert len(size)-sum(hit)-sum(evict)==size[-1]
                if m!='unlimited':
                    assert max(size)<=int(m)
                else:
                    assert not any(evict)
                stats[m] = [sum(hit),sum(evict),max(size)]
        audit.append(stats)
    t = np.array([[r['16'][m] for m in arms] for r in rows])
    assert t.shape==(128,5,5,4) and (t>0).all()
    assert np.array_equal(t[:,:,:,0],t[:,:,:,1:].sum(3))
    x = np.median(t[:,:,:,0],axis=2)/1000
    y = np.array([[p[m] for m in arms] for p in peaks])
    assert (y>0).all()
    report = {}
    for h in (0,2,4,6,'all'):
        mask = [h=='all' or r['key'][-1]==h for r in rows]
        a = x[mask]
        report[h] = dict(mean_us=dict(zip(arms,a.mean(0))),
            median_us=dict(zip(arms,np.median(a,axis=0))),
            range_us=dict(zip(arms,[[min(v),max(v)] for v in a.T])),
            mean_peak_bytes=dict(zip(arms,y[mask].mean(0))),
            hits_evictions_peak={m:np.mean([r[m] for r,k in zip(audit,mask) if k],0).tolist()
                                 for m in arms[1:]})
    ix = np.random.default_rng(826).integers(16,size=(10000,16))
    passed,failed = True,False
    for metric,values,threshold in [('time',x,1.05),('peak',y,.98)]:
        a = values.reshape(16,8,5).mean(1)[ix].mean(1)
        lo,hi = np.quantile(a[:,4]/a[:,1],[.0125,.9875])
        report[metric] = dict(ratio=values[:,4].mean()/values[:,1].mean(),ci=[lo,hi])
        passed &= hi<=threshold
        failed |= lo>threshold
    report['status'] = 'PASS' if passed else 'FAIL' if failed else 'UNCERTAIN'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
