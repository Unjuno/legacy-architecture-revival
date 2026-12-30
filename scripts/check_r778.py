"""Compare verified builds with and without candidate deduplication."""
from statistics import median
import numpy as np
from r777 import Path, json, sys, compile_panel


def audit(root):
    tasks = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    ref = list(map(json.loads,Path('results/r777/runs.jsonl').read_text().splitlines()))
    assert len(tasks)==len(ref)==1000
    valid = []
    for r,z in zip(tasks,ref):
        assert r['ids']==z['ids']
        valid.append(z['rows']['indexed']['panel'] is not None)
        for trial in r['rows'].values():
            assert len(trial['ns'])==5
            assert (compile_panel(r['ids'],trial['panel']) is not None)==valid[-1]
        assert r['rows']['1']['panel']==r['rows']['2']['panel']
    ok = np.array(valid)
    rng = np.random.default_rng(778)
    ix = rng.integers(100,size=(10000,10,100))+np.arange(10)[None,:,None]*100
    report = []
    for k in range(3):
        t = np.array([median(r['rows'][str(k)]['ns']) for r in tasks])/1000
        if not k:
            base = t
        lo,hi = np.quantile(t[ix].sum((1,2))/base[ix].sum((1,2)),[.025,.975])
        report.append(dict(mean=t.mean(),median=np.median(t),span=[t.min(),t.max()],
                           conditional=[t[ok].mean(),t[~ok].mean()],
                           ratio=t.mean()/base.mean(),ci=[lo,hi],
                           status='BASE' if not k else 'PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN'))
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    print(json.dumps(result))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
