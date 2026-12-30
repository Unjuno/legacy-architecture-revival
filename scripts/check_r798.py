"""Independent path-language replay and seed-cluster timing analysis."""
from statistics import median
import numpy as np
from r798 import Path,sys,json,cases,answer,truth,acquire,modes,sizes
from verify_faustus_marker_graph_parity import independent_accepts,independent_collisions


def verify(rows,first=79801):
    for r,(key,g,o,q) in zip(rows,cases(range(first,first+16)),strict=True):
        assert r['key']==list(key) and r['queries']==list(map(list,q))
        assert r['origins']=={str(i):x for i,x in o.items()}
        expected = {(node,label) for node,_,_,label in independent_collisions(independent_accepts(g,o))}
        assert r['expected']==truth(g,o,q)==[x in expected for x in q]
        for k in sizes:
            for m in modes:
                assert len(r[str(k)][m])==5
                assert answer(g,o,q[:k],acquire(),m)==r['expected'][:k]


def analyze(rows,arms,base,seed):
    assert len(rows)==256
    ix = np.random.default_rng(seed).integers(16,size=(10000,16))
    report = {}
    for k in sizes:
        rates = np.array([sum(r['expected'][:k])/k for r in rows])
        stats = {}
        timings = {m:np.array([median(r[str(k)][m]) for r in rows])/1000 for m in arms}
        for m,t in timings.items():
            a,b = [v.reshape(16,16).mean(1) for v in (t,timings[base])]
            ci = np.quantile(a[ix].sum(1)/b[ix].sum(1),[.025,.975]).tolist()
            stats[m] = dict(mean_us=t.mean(),median_us=np.median(t),range_us=[t.min(),t.max()],
                            ratio=a.mean()/b.mean(),ci=ci)
        strata = {}
        for d in (8,24):
            for n in (2,8):
                keep = [r['key'][2:]==[d,n] for r in rows]
                strata[f'{d}_{n}'] = dict(positive=rates[keep].mean(),
                    mean_us={m:t[keep].mean() for m,t in timings.items()})
        report[k] = dict(positive=rates.mean(),arms=stats,strata=strata)
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    verify(rows)
    report = analyze(rows,modes,'shape',798)
    lo,hi = report[6]['arms']['combined']['ci']
    report['status'] = 'PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN'
    for k in sizes:
        print(k,report[k]['positive'],[round(report[k]['arms'][m]['mean_us'],1) for m in modes])
    print(report['status'],report[6]['arms']['combined'])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
