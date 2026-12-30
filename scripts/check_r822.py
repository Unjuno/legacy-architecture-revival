"""Verify paired sessions and measure the interaction with target reuse."""
from collections import Counter
from r822 import Path,sys,cases,builder,arms
from check_r820 import json,np,truth,verify_index,independent_collisions,independent_accepts


def check(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    peaks = list(map(json.loads,(root/'peaks.jsonl').read_text().splitlines()))
    assert len(rows)==192
    pairs = {}
    for r,p,(key,g,jobs) in zip(rows,peaks,cases(),strict=True):
        assert r['key']==p['key']==list(key)
        assert r['jobs']==json.loads(json.dumps(jobs))
        period = key[-1]
        signature = jobs[:4],[(o,[l for _,l in q]) for o,q in jobs]
        assert pairs.setdefault(key[:-1],signature)==signature
        targets = Counter(t for _,q in jobs for t,_ in q)
        assert len(targets)==6*period and set(targets.values())=={16//period}
        assert all(0<p[m] for m in arms)
        verify_index(g)
        runs = [builder(g,m) for m in arms]
        for (o,q),expected in zip(jobs,r['expected'],strict=True):
            hits = independent_collisions(independent_accepts(g,o))
            labels = {(t,l) for t,_,_,l in hits}
            assert expected==truth(g,o,q)==[x in labels for x in q]
            assert all(run(o,q)==expected for run in runs)
    assert len(pairs)==96
    ix = np.random.default_rng(822).integers(16,size=(10000,16))
    report = {}
    boot = {}
    for period in (4,16):
        subset = [r for r in rows if r['key'][-1]==period]
        assert [r['key'][0] for r in subset]==np.repeat(np.arange(82201,82217),6).tolist()
        t = np.array([[r['16'][m] for m in arms] for r in subset])
        assert t.shape==(96,4,5,4) and (t>0).all()
        assert np.array_equal(t[:,:,:,0],t[:,:,:,1:].sum(3))
        a = np.median(t,axis=2)/1000
        x = a[:,:,0]
        draws = x.reshape(16,6,4).mean(1)[ix].mean(1)
        boot[period] = draws[:,3]/draws[:,:2].min(1)
        repeats = [16-len({json.dumps(j,sort_keys=True) for j in r['jobs']}) for r in subset]
        report[period] = dict(ratio=x[:,3].mean()/x[:,:2].mean(0).min(),
            ci=np.quantile(boot[period],[.0125,.9875]).tolist(),
            mean_us=dict(zip(arms,a.mean(0).tolist())),
            median_us=dict(zip(arms,np.median(x,axis=0).tolist())),
            range_us=dict(zip(arms,[[min(y),max(y)] for y in x.T])),
            mean_peak_bytes={m:np.mean([p[m] for p in peaks if p['key'][-1]==period]) for m in arms},
            positive=np.mean([r['expected'] for r in subset]),exact_job_repeats=sum(repeats))
    lo,hi = report[4]['ci']
    low,high = np.quantile(boot[16]-boot[4],[.0125,.9875])
    report['difference'] = report[16]['ratio']-report[4]['ratio']
    report['difference_ci'] = [low,high]
    report['status'] = ('PASS' if hi<=.75 and low>=.2 else
                        'FAIL' if lo>.75 or high<.2 else 'UNCERTAIN')
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
