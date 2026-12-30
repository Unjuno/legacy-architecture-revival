"""Separate frozen-policy reuse from a full offline charge."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    hist = json.loads(Path('results/r339/meta.json').read_text())['fits']
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==384
    out = dict(arms={},tests={})
    data = {}
    for a in 'APHFNUV':
        p = [r[a] for r in rows]
        exact = np.array([z['exact'] for z in p],int)
        acc = np.array([z['correct'] for z in p])/128
        long = np.array([sum(q>=127 for q,_ in z['trace'][36:])/12 for z in p])
        data[a] = dict(exact=exact,accuracy=acc,long=long)
        prior = sum(z[k] for z in hist for k in ('data','prep','fit')) if a in 'FNUV' else 0
        setup = (meta['setup'] if a=='A' else sum(meta['load']) if a in 'FNUV' else 0)
        local = [sum(z[k] for k in ('supply','weight','build','execute')) for z in p]
        reuse = setup+sum(local)+sum(r.get('cal',0) for r in rows)
        out['arms'][a] = dict(exact=int(sum(exact)),by_seed=exact.reshape(3,128).sum(1).tolist(),
            accuracy=acc.mean(),supply_ns=sum(z['supply'] for z in p),
            build_ns=sum(z['build'] for z in p),reuse_ns=reuse,prior_ns=prior,total_ns=reuse+prior,
            local_ns_min_median_max=np.percentile(local,[0,50,100]).tolist(),
            long_tail=sum(q>=127 for z in p for q,_ in z['trace'][36:]))
    ix = np.random.default_rng(369).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for a,b,metric,margin in [('U','F','long',.25),('V','N','long',.25),
                              ('U','F','exact',.05),('V','N','exact',.05),
                              ('V','P','exact',.05),('V','A','accuracy',-.01)]:
        d = data[a][metric]-data[b][metric]
        lo,hi = np.quantile(d.reshape(24,16).mean(1)[ix].mean((1,2)),[.004,.996])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=margin else
                    'FAIL' if hi<margin else 'UNCERTAIN')
        e = data[a]['exact']-data[b]['exact']
        out['tests'][a+'-'+b+'_'+metric] = dict(metric=metric,delta=d.mean(),lo=lo,hi=hi,decision=decision,
            gains=int(sum(e>0)),losses=int(sum(e<0)),unchanged=int(sum(e==0)),
            same_set=sum(set(q for q,_ in r[a]['trace'])==set(q for q,_ in r[b]['trace']) for r in rows))
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
