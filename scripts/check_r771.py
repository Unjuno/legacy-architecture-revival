"""Independent four-column separation and cost checks."""
from itertools import combinations
from statistics import median
import numpy as np
from r771 import prior, maps, Path, json, sys
from check_r755 import hits, keys


def feasible(ids):
    pairs = list(combinations(ids,2))
    columns = {sum(((keys[i] in h)!=(keys[j] in h))<<b
                   for b,(i,j) in enumerate(pairs)) for h in hits}
    unions = {x|y for x in columns for y in columns}
    full = (1<<len(pairs))-1
    return any((x|y)==full for x in unions for y in unions)


def audit(rows):
    seen = prior()
    report = {k:rows[0][k] for k in ('index_ns','static_ns')}
    assert [(r['seed'],r['j']) for r in rows]==[(s,i) for s in range(7691,7694) for i in range(100)]
    for r in rows:
        ids = r['ids']
        sig = min(tuple(sorted(p[i] for i in ids)) for p in maps)
        assert sig not in seen and len(set(ids))==8
        seen.add(sig)
        ok = feasible(ids)
        for z in r['rows'].values():
            assert (z['panel'] is not None)==ok
            if ok:
                assert len(set(z['panel']))==4
                for i in ids:
                    code = sum((keys[i] in hits[p])<<b for b,p in enumerate(z['panel']))
                    assert z['table'][code]==i
    times = {}
    ok = np.array([r['rows']['exact']['first'] for r in rows])
    for name in ['exact','rare','assist','direct','full']:
        group = [r['rows'][name] for r in rows]
        t = np.array([median(map(sum,g['ns'])) for g in group])/1000
        times[name] = t
        report[name] = dict(mean=t.mean(),median=np.median(t),minimum=t.min(),maximum=t.max(),
                            feasible=t[ok].mean(),impossible=t[~ok].mean(),
                            first=sum(g['first'] for g in group))
    rng = np.random.default_rng(771)
    a,b = times['rare'],times['exact']
    ratios = []
    for _ in range(100):
        ix = (rng.integers(100,size=(100,3,100))+np.arange(3)[None,:,None]*100).reshape(100,300)
        ratios.extend(a[ix].sum(1)/b[ix].sum(1))
    lo,hi = np.quantile(ratios,[.025,.975])
    report.update(ci=[lo,hi],ratio=a.mean()/b.mean(),
                  decision='PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN')
    if a.mean()<b.mean():
        report['index_tasks'] = int(np.ceil(report['index_ns']/1000/(b.mean()-a.mean())))
    return report


if __name__ == '__main__':
    report = audit(list(map(json.loads,Path(sys.argv[1]).read_text().splitlines())))
    print(report)
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(report,indent=2),file=f)
