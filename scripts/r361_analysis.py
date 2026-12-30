"""Paired ratios of charged times with stratified cohort uncertainty."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def summary(x):
    return dict(mean=x.mean(),min_median_max=np.percentile(x,[0,50,100]).tolist())


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==meta['replayed']==768
    out = dict(arms={},contrasts={},materialized=summary(np.array([r['materialized'] for r in rows])))
    fixed = np.array([r['common']+r['Cbank']['retrieve'] for r in rows])
    offline = meta['setup']/768+np.repeat([r['cal']/16 for r in rows[::16]],16)
    data = {}
    for a in 'CAL':
        records = [r[a] for r in rows]
        acq = np.array([z['acquire'] for z in records])
        local = fixed+acq+np.array([z['select']+z['execute'] for z in records])
        exact = np.array([z['exact'] for z in records],int)
        data[a] = dict(acquire=acq,total=local+offline,exact=exact)
        out['arms'][a] = dict(exact=int(sum(exact)),by_seed=exact.reshape(3,256).sum(1).tolist(),
            accuracy=np.mean([z['correct'] for z in records])/128,
            acquire_ns=int(acq.sum()),total_ns=int((local+offline).sum()),
            local_ns=summary(local),acquisition_ns=summary(acq))
    ix = np.random.default_rng(361).integers(16,size=(10000,3,16))+np.arange(3)[None,:,None]*16
    for metric,limit in [('acquire',2),('total',1.05),('exact',.01)]:
        def block(a):
            return data[a][metric].reshape(48,16).sum(1)
        x = block('A')
        y = block('C' if metric=='exact' else 'L')
        def contrast(a,b):
            return (a-b)/768 if metric=='exact' else a/b
        samples = contrast(x[ix].sum((1,2)),y[ix].sum((1,2)))
        lo,hi = np.quantile(samples,[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=limit else
                    'FAIL' if hi<limit else 'UNCERTAIN')
        out['contrasts'][metric] = dict(estimate=contrast(x.sum(),y.sum()),lo=lo,hi=hi,
            decision=decision,by_seed=[contrast(u.sum(),v.sum()) if metric!='exact'
            else (u.sum()-v.sum())/256 for u,v in zip(x.reshape(3,16),y.reshape(3,16))])
    d = data['A']['exact']-data['C']['exact']
    out['changes'] = dict(gains=int(sum(d>0)),losses=int(sum(d<0)),unchanged=int(sum(d==0)))
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
