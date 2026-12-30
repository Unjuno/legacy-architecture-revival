"""Measure retrieval savings, coverage and end-to-end propagation."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from r360_analysis import coverage


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==384
    skip = np.array([r['skipped']/r['blocks'] for r in rows])
    out = dict(arms={},tests={},exact=sum(r['L']['exact'] for r in rows),
               covered=sum(coverage(r,'Cbank') for r in rows),
               accuracy=np.mean([r['L']['correct'] for r in rows])/128,
               skipped=skip.mean(),skipped_range=np.percentile(skip,[0,50,100]).tolist())
    hist = np.sum([r['hist'] for r in rows],axis=0)
    dense = 32*sum(hist[1:])
    scalar = hist[1]+2*hist[2]
    out.update(hist=hist.tolist(),pass_fraction=(hist@np.arange(33))/sum(r['graphs'] for r in rows),
               narrow_fraction=sum(hist[1:3])/sum(hist),suffix_slots_saved=(32*sum(hist[1:3])-scalar)/dense)
    fixed = meta['setup']/384+np.repeat([r['cal']/16 for r in rows[::16]],16)
    data = {}
    for a in 'PS':
        pairs = [[t for t in r['times'] if t['arm']==a] for r in rows]
        retrieval = np.array([[t['retrieve'] for t in pair] for pair in pairs])
        local = np.array([[sum(t[k] for k in ('common','retrieve','acquire','select','execute'))
                           for t in pair] for pair in pairs])
        data[a] = dict(retrieve=retrieval.mean(1),total=local.mean(1)+fixed)
        out['arms'][a] = dict(retrieve_ns=data[a]['retrieve'].sum(),total_ns=data[a]['total'].sum(),
            local_ns_min_median_max=np.percentile(local,[0,50,100]).tolist(),
            retrieval_ns_min_median_max=np.percentile(retrieval,[0,50,100]).tolist())
    ix = np.random.default_rng(365).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for k,margin in [('retrieve',1.10),('total',1.05)]:
        x,y = [data[a][k].reshape(24,16).sum(1) for a in 'PS']
        lo,hi = np.quantile(x[ix].sum((1,2))/y[ix].sum((1,2)),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=margin else
                    'FAIL' if hi<margin else 'UNCERTAIN')
        out['tests'][k] = dict(ratio=x.sum()/y.sum(),lo=lo,hi=hi,decision=decision,
            by_seed=(x.reshape(3,8).sum(1)/y.reshape(3,8).sum(1)).tolist())
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
