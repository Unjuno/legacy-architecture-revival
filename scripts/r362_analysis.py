"""Compare actual dispatch with both fixed paths, charging rule fitting."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==768
    assert meta['rule']==json.loads((root/'rule.json').read_text())
    fixed = np.array([r['common']+r['Cbank']['retrieve'] for r in rows])
    offline = meta['setup']/768+np.repeat([r['cal']/16 for r in rows[::16]],16)
    fit = meta['rule']['ns']
    out = dict(arms={},tests={},routes={},fit_ns=fit)
    data = {}
    for a in 'ALD':
        p = [r[a] for r in rows]
        acq = np.array([z['acquire'] for z in p])
        local = fixed+acq+np.array([z['select']+z['execute'] for z in p])
        total = local+offline+(fit/768 if a=='D' else 0)
        data[a] = dict(acquire=acq,total=total)
        out['arms'][a] = dict(exact=sum(z['exact'] for z in p),
            accuracy=np.mean([z['correct'] for z in p])/128,
            acquire_ns=int(acq.sum()),total_ns=int(total.sum()),
            local_ns_min_median_max=np.percentile(local,[0,50,100]).tolist())
    for route in 'AL':
        mask = np.array([r['route']==route for r in rows])
        out['routes'][route] = dict(n=int(mask.sum()),
            filled=int(sum(r['materialized'] for r in rows if r['route']==route)),
            acquire_ns={a:int(data[a]['acquire'][mask].sum()) for a in data})
    ix = np.random.default_rng(362).integers(16,size=(10000,3,16))+np.arange(3)[None,:,None]*16
    for metric,margin in [('acquire',1.02),('total',1.005)]:
        x,y = [data[a][metric].reshape(48,16).sum(1) for a in 'LD']
        lo,hi = np.quantile(x[ix].sum((1,2))/y[ix].sum((1,2)),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=margin else
                    'FAIL' if hi<margin else 'UNCERTAIN')
        out['tests'][metric] = dict(ratio=x.sum()/y.sum(),lo=lo,hi=hi,decision=decision,
            by_seed=(x.reshape(3,16).sum(1)/y.reshape(3,16).sum(1)).tolist())
    out['reuse_ns'] = out['arms']['D']['total_ns']-fit
    savings = (data["L"]["total"]-data["D"]["total"]+fit/768).reshape(48,16).sum(1)
    out["reuse_savings_ns_99"] = np.quantile(savings[ix].sum((1,2)),[.005,.995]).tolist()
    with gzip.open('results/r361/tasks.jsonl.gz','rt') as f:
        previous = list(map(json.loads,f))
    prior = json.loads(Path('results/r361/meta.json').read_text())['setup']
    for r in previous:
        prior += r['common']+r['Cbank']['retrieve']+r.get('cal',0)
        prior += sum(r[a][k] for a in 'AL' for k in ('acquire','select','execute'))
    out['training_pair_collection_ns'] = prior
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
