"""Verify v2 predictions and bootstrap paired construction-plus-query costs."""
from statistics import median
import numpy as np
from r796 import Path,sys,json,cases,arms,engine


def check(rows):
    rows.sort(key=lambda r:(r['seed'],r['channel']))
    report = {}
    for seed in range(79601,79617):
        gold,clean,degraded = cases(seed)
        for i,batch in enumerate((clean,degraded)):
            row = rows[(seed-79601)*2+i]
            assert row['seed']==seed and row['gold']==gold
            assert len(row['orders'])==5 and all(sorted(o)==sorted(arms) for o in row['orders'])
            for arm in arms:
                fn = engine(arm)
                assert [fn(*x) for x in batch]==row['expected']
    for j,name in enumerate(('clean','degraded')):
        subset = rows[j::2]
        report[name] = [sum(x==a and y==b for r in subset for x,y in zip(r['gold'],r['expected']))
                        for a,b in ((True,True),(True,False),(False,True),(False,False))]
    ix = np.random.default_rng(796).integers(16,size=(10000,16))
    times = {m:np.array([median(map(sum,r[m])) for r in rows]).reshape(16,2)/1e6 for m in arms}
    for m,t in times.items():
        ratios = {}
        for ref in ('dictionary','regex'):
            b = times[ref]
            lo,hi = np.quantile(t[ix].sum((1,2))/b[ix].sum((1,2)),[.025,.975])
            ratios[ref] = [t.mean()/b.mean(),lo,hi]
        report[m] = dict(ms=t.mean(),median=np.median(t),span=[t.min(),t.max()],
                         channels=t.mean(0).tolist(),ratios=ratios)
    _,lo,hi = report['nested']['ratios']['dictionary']
    report['status'] = 'PASS' if hi<=.90 else 'FAIL' if lo>.90 else 'UNCERTAIN'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = check(list(map(json.loads,(root/'runs.jsonl').read_text().splitlines())))
    print(report['status'],report['clean'],report['degraded'])
    for arm in arms:
        print(arm,report[arm]['ms'],report[arm]['ratios'])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
