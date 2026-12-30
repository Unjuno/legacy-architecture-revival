"""Seed-paired estimates for direct acquisition and projected execution."""
from statistics import median
from pathlib import Path
import sys
import json
import numpy as np


def analyze(rows,first=79201,arms=('original','sensor','projection','both'),rng_seed=792,calls=31,alpha=.025):
    ordered = sorted(rows,key=lambda r:(r['seed'],r['kind']))
    assert [(r['seed'],r['kind']) for r in ordered]==[
        (s,k) for s in range(first,first+16) for k in ('copies','dense')]
    for r in ordered:
        assert len(r['counts'])==16 and len(r['orders'])==5
        assert all(sorted(o)==sorted(arms) for o in r['orders'])
        assert all(len(r[a])==5 and all(t['calls']==calls for t in r[a]) for a in arms)
    ix = np.random.default_rng(rng_seed).integers(16,size=(10000,16))
    report = dict(events=sum(sum(r['counts']) for r in ordered))
    for field in ('build','total'):
        out = {}
        for arm in arms:
            x = np.array([median(t[field] for t in r[arm]) for r in ordered]).reshape(16,2)/1e6
            if arm==arms[0]:
                base = x
            lo,hi = np.quantile(x[ix].sum((1,2))/base[ix].sum((1,2)),[alpha/2,1-alpha/2])
            out[arm] = dict(ms=x.mean(),median=np.median(x),span=[x.min(),x.max()],
                            graph_ms=x.mean(0).tolist(),ratio=x.mean()/base.mean(),ci=[lo,hi])
        report[field] = out
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = analyze(list(map(json.loads,(root/'runs.jsonl').read_text().splitlines())))
    for field,name,gate in [('build','sensor',.8),('total','both',.95)]:
        lo,hi = report[field][name]['ci']
        report[field][name]['status'] = 'PASS' if hi<=gate else 'FAIL' if lo>gate else 'UNCERTAIN'
    print(report['events'])
    for arm,r in report['total'].items():
        print(arm,report['build'][arm]['ms'],r['ms'],r['graph_ms'],r['ratio'],r['ci'])
    print(report['build']['sensor'])
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
