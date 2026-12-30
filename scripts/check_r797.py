from statistics import median
import numpy as np
from r797 import Path,sys,json,arms,fixtures,make,query_plan,acquire,LABEL,REGEX_TRANSITIONS


def analyze(rows):
    assert query_plan(acquire(),LABEL)==(REGEX_TRANSITIONS,{3})
    rows.sort(key=lambda r:(r['seed'],r['kind']))
    assert [(r['seed'],r['kind']) for r in rows]==[
        (seed,k) for seed in range(79701,79717) for k in ('cycles','paths')]
    for row in rows:
        batch = list(fixtures(row['seed'],row['kind']))
        assert all(sorted(o)==sorted(arms) for o in row['orders'])
        for arm in arms:
            fn = make(arm)
            assert len(row[arm])==5
            assert [fn(*args) for args in batch]==row['expected']
    report = {}
    ix = np.random.default_rng(797).integers(16,size=(10000,16))
    for arm in arms:
        t = np.array([median(map(sum,r[arm])) for r in rows]).reshape(16,2)/1e6
        if arm=='matched':
            base = t
        lo,hi = np.quantile(t[ix].sum((1,2))/base[ix].sum((1,2)),[.025,.975])
        report[arm] = dict(ms=t.mean(),median=np.median(t),span=[t.min(),t.max()],
                           cycles_paths=t.mean(0).tolist(),ratio=t.mean()/base.mean(),ci=[lo,hi],
                           setup_us=np.mean([median(s[0] for s in r[arm]) for r in rows])/1000)
    lo,hi = report['compiled']['ci']
    report['decision'] = 'PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = analyze(list(map(json.loads,(root/'runs.jsonl').read_text().splitlines())))
    print(json.dumps(report))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
