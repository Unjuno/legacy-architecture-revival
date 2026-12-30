from statistics import median
import numpy as np
from r775 import Path, sys, json, compile_panel


def audit(root):
    source = Path('results/r775/runs.jsonl').read_text().splitlines()
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    assert len(rows)==len(source)==600
    for r,s in zip(rows,source):
        ref = json.loads(s)
        assert r['ids']==ref['ids']
        for v in r['rows'].values():
            assert len(v['ns'])==5
            assert (compile_panel(r['ids'],v['panel']) is None)==(ref['rows']['0']['table'] is None)
    t = np.array([[median(r['rows'][str(k)]['ns']) for r in rows] for k in range(4)])/1000
    rng = np.random.default_rng(776)
    ix = rng.integers(100,size=(10000,6,100))+np.arange(6)[None,:,None]*100
    lo,hi = np.quantile(t[3][ix].sum((1,2))/t[1][ix].sum((1,2)),[.025,.975])
    setup = json.loads((root/'setup.json').read_text())
    report = dict(mean=t.mean(1).tolist(),median=np.median(t,axis=1).tolist(),
                  ranges=np.stack([t.min(1),t.max(1)]).tolist(),ratio=t[3].mean()/t[1].mean(),
                  ci=[lo,hi],status='PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN')
    for k,cost in [(0,0),(1,setup['one_ns'])]:
        saved = (t[k]-t[3]).mean()
        if saved>0:
            report[f'break_even_vs_{k}'] = int(np.ceil((setup['index_ns']-cost)/1000/saved))
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    print(report)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
