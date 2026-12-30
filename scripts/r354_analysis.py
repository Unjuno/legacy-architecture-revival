"""Calibration is the resampling unit. All costs in ns."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def stats(x):
    return dict(zip(('min','median','max'),np.percentile(x,[0,50,100]).tolist()))


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    train,test = rows[:4096],rows[4096:]
    out = dict(setup=meta['setup'],arms={},contrasts={})
    scores = {}
    for a in 'PLCB':
        p = [r['pred'][a] for r in test]
        x = np.array([z['correct'] for z in p])/128
        scores[a] = x.reshape(3,16,16).mean(2)
        cost = [r['common']+r['acq']+z['build']+z['execute'] for r,z in zip(test,p)]
        record = out['arms'][a] = dict(accuracy=x.mean(),by_seed=scores[a].mean(1).tolist(),
            edges=sum(z['edges'] for z in p),exact=sum(z['exact'] for z in p),
            constant_masks=sum(bytes.fromhex(z['model'])[10] in (0,31) for z in p),
            batch128=stats(cost),online_sum=sum(cost)+sum(r.get('cal',0) for r in test),
            build=stats([z['build'] for z in p]),execute=stats([z['execute'] for z in p]))
        if a!='B':
            tail = dict(P='passive_tail',L='late',C='acq')[a]
            data = sum(r['common']+r[tail]+r['encode'+a]+r['target']+
                       (r.get('cal',0) if a=='C' else 0) for r in train)
            fits = [v['ns'] for k,v in meta['fits'].items() if k.startswith(a)]
            record.update(data=data,fit=fits,total=meta['setup']+data+sum(fits)+record['online_sum'])
        else:
            record['total'] = meta['setup']+record['online_sum']
    ix = np.random.default_rng(354).integers(16,size=(10000,3,16))
    for a in 'PLB':
        delta = scores['C']-scores[a]
        values = delta[np.arange(3)[:,None],ix].mean((1,2))
        lo,hi = np.percentile(values,[.5,99.5])
        threshold = -.01 if a=='B' else .01
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=threshold else
                    'FAIL' if hi<threshold else 'UNCERTAIN')
        out['contrasts']['C-'+a] = dict(mean=delta.mean(),lo=lo,hi=hi,decision=decision)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
