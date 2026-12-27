"""Coverage and transfer to end-to-end decisions."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r310 import equivalent


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==768
    out = dict(arms={},contrasts={})
    results = {}
    for a in 'CQ':
        def coverage(r):
            t,b = r['gold']
            pool = np.frombuffer(bytes.fromhex(r[a]['pool']),np.uint8).reshape(1024,12)
            return any(equivalent(bytes(u),t+[b]) for u in pool[:,1:])
        covered = np.array([coverage(r) for r in rows],int)
        exact = np.array([r[a]['exact'] for r in rows],int)
        assert np.all(exact<=covered)
        results[a] = dict(covered=covered,exact=exact)
        rec = out['arms'][a] = dict(accuracy=np.mean([r[a]['correct'] for r in rows])/128)
        for k,v in results[a].items():
            rec[k] = int(v.sum())
            rec[k+'_by_seed'] = v.reshape(3,256).sum(1).tolist()
        stages = {k:sum(r[a][k] for r in rows) for k in ('retrieve','acquire','select','execute')}
        rec['stage_ns'] = stages
        rec['total_ns'] = sum(stages.values())+meta['setup']+sum(r['common']+r.get('cal',0) for r in rows)
        times = [r['common']+sum(r[a][k] for k in stages) for r in rows]
        rec['local_ns_min_median_max'] = np.percentile(times,[0,50,100]).tolist()
    ix = np.random.default_rng(359).integers(16,size=(10000,3,16))+np.arange(3)[None,:,None]*16
    for metric in ('covered','exact'):
        d = results['Q'][metric]-results['C'][metric]
        lo,hi = np.quantile(d.reshape(48,16).mean(1)[ix].mean((1,2)),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else
                    'FAIL' if hi<.01 else 'UNCERTAIN')
        out['contrasts'][metric] = dict(delta=d.mean(),lo=lo,hi=hi,decision=decision,
            gains=int(sum(d>0)),losses=int(sum(d<0)),unchanged=int(sum(d==0)))
    out['transfer'] = {}
    for i in (-1,0,1):
        mask = results['Q']['covered']-results['C']['covered']==i
        out['transfer'][str(i)] = dict(n=int(mask.sum()),gains=int(sum(d[mask]>0)),losses=int(sum(d[mask]<0)))
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
