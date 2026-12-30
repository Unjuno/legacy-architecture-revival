"""R380 paired exact-language contrasts and intervention uptake."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as src:
        rows = list(map(json.loads,src))
    assert len(rows)==384
    ix = np.random.default_rng(380).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    data,stats,tests = {},{},{}
    for a in 'CXGRKPT':
        group = [r[a] for r in rows]
        data[a] = np.array([int(z['exact']) for z in group])
        stats[a] = dict(exact=int(data[a].sum()),by_seed=data[a].reshape(3,128).sum(1).tolist(),
                        accuracy=sum(z['correct'] for z in group)/49152)
        if a!='T':
            stats[a].update(removed_rows=sum(len(z['removed']) for z in group),
                            affected_banks=sum(bool(z['removed']) for z in group),
                            affected_selection=sum(r[a]['selected']!=r['C']['selected'] for r in rows),
                            changed_queries=sum(r[a]['trace']!=r['C']['trace'] for r in rows))
    for a,b in ('RX','KG','GT','PX','CX','CG','XG'):
        d = data[a]-data[b]
        rec = dict(delta=d.mean(),gains=int(sum(d>0)),losses=int(sum(d<0)),same=int(sum(d==0)))
        if a+b in ('RX','KG','GT'):
            samples = d.reshape(24,16).mean(1)[ix].mean((1,2))
            lo,hi = np.quantile(samples,[.008,.992])
            decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.05 else
                        'FAIL' if hi<.05 else 'UNCERTAIN')
            rec.update(lo=lo,hi=hi,decision=decision)
        tests[a+'-'+b] = rec
    return dict(arms=stats,contrasts=tests)


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
