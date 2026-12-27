"""Separate retrospective case accounting from fresh paired decisions."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def summarize(root,fresh):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/('tasks.jsonl.gz' if fresh else 'replay.gz'),'rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==768
    out = dict(arms={},contrasts={})
    exact = {}
    covered = np.array([r['frontier']['covered'] for r in rows])
    for a in 'BJWF':
        p = [r['pred'][a] for r in rows]
        e = exact[a] = np.array([z['exact'] for z in p],int)
        rec = out['arms'][a] = dict(exact=int(e.sum()),by_seed=e.reshape(3,256).sum(1).tolist(),
            accuracy=np.mean([z['correct'] for z in p])/128)
        if fresh:
            local = np.array([r['common']+r['acq']+r['select']+z['execute']+
                              (r['search'] if a!='B' else 0)+(r['rank'] if a in 'WF' else 0)
                              for r,z in zip(rows,p)])
            rec.update(local_ns_min_median_max=np.percentile(local,[0,50,100]).tolist(),
                       total_ns=int(local.sum())+meta['setup']+sum(r.get('cal',0) for r in rows))
    missed = covered & (exact['J']==0)
    out.update(covered=int(covered.sum()),missed=int(missed.sum()),
               rescued={a:int(exact[a][missed].sum()) for a in 'BWF'},
               bank_ties=sum(r['cost'][1]==r['cost'][2] for r in rows))
    ix = np.random.default_rng(357).integers(16,size=(10000,3,16))+np.arange(3)[None,:,None]*16
    for a,b in ('WJ','FB','FJ','FW','JB'):
        d = exact[a]-exact[b]
        rec = out['contrasts'][a+'-'+b] = dict(delta=d.mean(),gains=int(sum(d>0)),
            losses=int(sum(d<0)),unchanged=int(sum(d==0)))
        if fresh and a+b in ('WJ','FB','FJ'):
            lo,hi = np.quantile(d.reshape(48,16).mean(1)[ix].mean((1,2)),[.005,.995])
            decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else
                        'FAIL' if hi<.01 else 'UNCERTAIN')
            rec.update(lo=lo,hi=hi,decision=decision)
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    print(json.dumps(dict(replay=summarize(root,False),fresh=summarize(root,True)),indent=2))
