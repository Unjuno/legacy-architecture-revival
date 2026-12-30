"""Audit disjointness, replay four-bit decoders and bootstrap build costs."""
import numpy as np
from statistics import median
from r769 import Path, sys, json, maps, methods, compile_panel


def analyze(root):
    seen = set()
    offline = []
    results = []
    for seed in range(7691,7694):
        tr = json.loads((root/f'train{seed}.json').read_text())
        test = list(map(json.loads,(root/f'test{seed}.jsonl').read_text().splitlines()))
        assert len(test)==100 and len(tr['ids'])==len(tr['labels'])==512
        for ids in tr['ids']+[r['ids'] for r in test]:
            assert len(set(ids))==len(ids)==8
            signature = min(tuple(sorted(p[k] for k in ids)) for p in maps)
            assert signature not in seen
            seen.add(signature)
        for ids,panel in zip(tr['ids'],tr['labels']):
            if panel is not None:
                assert compile_panel(ids,panel)
        offline.append(dict(ns=sum(tr['ns']),missing=tr['labels'].count(None)))
        for row in test:
            assert set(row['rows'])==set(methods)
            for r in row['rows'].values():
                assert len(r['ns'])==3
                assert r['table']==compile_panel(row['ids'],r['panel'])
                assert r['first']==(compile_panel(row['ids'],r['proposal']) is not None)
                assert (r['table'] is None)==(row['rows']['exact']['table'] is None)
            results.append(row['rows'])
    costs = {m:np.array([median(map(sum,r[m]['ns'])) for r in results]) for m in methods}
    report = dict(offline=offline,valid=sum(r['exact']['first'] for r in results))
    for m,t in costs.items():
        report[m] = dict(first=sum(r[m]['first'] for r in results),
                         mean_us=t.mean()/1000,median_us=np.median(t)/1000,
                         range_us=[float(t.min()/1000),float(t.max()/1000)])
    rng = np.random.default_rng(769)
    ratios = []
    for _ in range(100):
        ix = (rng.integers(100,size=(100,3,100))+np.arange(3)[None,:,None]*100).reshape(100,300)
        ratios.extend(costs['assist'][ix].sum(1)/costs['full'][ix].sum(1))
    lo,hi = np.quantile(ratios,[.025,.975])
    report.update(ratio=costs['assist'].mean()/costs['full'].mean(),ci=[lo,hi],
                  decision='PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN')
    return report


if __name__=='__main__':
    report = analyze(Path(sys.argv[1]))
    print(report)
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(report,indent=2),file=f)
