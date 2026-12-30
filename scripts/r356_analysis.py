"""Paired exact recovery, proposal coverage and cost under a shared supplier."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    old = json.loads(Path('results/r355/summary.json').read_text())['arms']
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==768
    out = dict(arms={},contrasts={},setup_ns=meta['setup'])
    exact = {}
    for a in 'USTJKB':
        p = [r['pred'][a] for r in rows]
        e = exact[a] = np.array([z['exact'] for z in p],int)
        local = np.array([r['common']+r['acq']+z['build']+z['execute'] for r,z in zip(rows,p)])
        online = int(local.sum())+sum(r.get('cal',0) for r in rows)
        offline = meta['setup']
        fit = 0
        if a in 'ST':
            offline += sum(meta['loads'][a])
            fit = old[a]['data']+sum(old[a]['fit'])
        rec = out['arms'][a] = dict(exact=int(e.sum()),by_seed=e.reshape(3,256).sum(1).tolist(),
            accuracy=np.mean([z['correct'] for z in p])/128,
            local_ns_min_median_max=np.quantile(local,[0,.5,1]).tolist(),
            online_ns=online,setup_load_ns=offline,prior_data_fit_ns=fit,
            total_ns=online+offline+fit)
        if a!='B':
            rec.update(covered=sum(z['covered'] for z in p),
                       distinct=np.mean([z['distinct'] for z in p]),
                       observed_errors=np.mean([z['loss'] for z in p]))
    ix = np.random.default_rng(356).integers(16,size=(10000,3,16))+np.arange(3)[None,:,None]*16
    for a,b in ('SU','TU','SJ','TJ','TS'):
        delta = exact[a]-exact[b]
        margin = -.01 if b=='J' else .01
        lo,hi = np.quantile(delta.reshape(48,16).mean(1)[ix].mean((1,2)),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=margin else
                    'FAIL' if hi<margin else 'UNCERTAIN')
        out['contrasts'][a+'-'+b] = dict(delta=delta.mean(),lo=lo,hi=hi,decision=decision,
            gains=int(sum(delta>0)),losses=int(sum(delta<0)),unchanged=int(sum(delta==0)))
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
