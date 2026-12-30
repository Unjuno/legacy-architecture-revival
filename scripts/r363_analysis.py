"""Six balanced orders per task. Independent units remain calibration groups."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    assert meta['rule']==json.loads(Path('results/r362/rule.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==384
    prior = json.loads(Path('results/r362/summary.json').read_text())
    out = dict(fit_ns=prior['fit_ns'],training_ns=prior['training_pair_collection_ns'],
               dense=sum(r['route']=='A' for r in rows),arms={},tests={})
    fixed = meta['setup']/384+np.repeat([r['cal']/16 for r in rows[::16]],16)
    data = {}
    for a in 'ALD':
        acq = np.array([[t[a][0] for t in r['times']] for r in rows])
        local = np.array([[t['common']+t['retrieve']+sum(t[a]) for t in r['times']] for r in rows])
        extra = fixed+(meta['load']/384 if a=='D' else 0)
        data[a] = dict(acquire=np.median(acq,axis=1),total=np.median(local,axis=1)+extra)
        rec = out['arms'][a] = dict(exact=sum(r[a]['exact'] for r in rows),
            accuracy=np.mean([r[a]['correct'] for r in rows])/128,
            acquire_ns=data[a]['acquire'].sum(),total_ns=data[a]['total'].sum(),
            mean_acquire_ns=acq.sum()/6,mean_total_ns=local.sum()/6+extra.sum(),
            raw_local_ns_min_median_max=np.percentile(local,[0,50,100]).tolist())
        rec['acquire_ns_by_position'] = [sum(t[a][0] for r in rows for t in r['times']
                                                if t['order'][j]==a)/2 for j in range(3)]
    ix = np.random.default_rng(363).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for k,margin in [('acquire',1.02),('total',1.005)]:
        x,y = [data[a][k].reshape(24,16).sum(1) for a in 'LD']
        lo,hi = np.quantile(x[ix].sum((1,2))/y[ix].sum((1,2)),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=margin else
                    'FAIL' if hi<margin else 'UNCERTAIN')
        out['tests'][k] = dict(ratio=x.sum()/y.sum(),lo=lo,hi=hi,decision=decision,
            by_seed=(x.reshape(3,8).sum(1)/y.reshape(3,8).sum(1)).tolist())
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
