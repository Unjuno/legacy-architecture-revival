"""Paired exact recovery and descriptive outcomes of repeated questions."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r310 import run


def summarize(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==1536
    exact = {}
    out = dict(arms={},contrasts={})
    for a in 'CRP':
        e = exact[a] = np.array([r[a]['exact'] for r in rows],int)
        times = [r['common']+sum(r[a][k] for k in ('acquire','select','execute')) for r in rows]
        total = meta['setup']+sum(times)+sum(r.get('cal',0) for r in rows)
        pairs = np.zeros((2,2),int)
        tasks = 0
        for r in rows:
            t,b = r['gold']
            seen = {}
            for q,y in r[a]['trace']:
                if q in seen:
                    x = bin(q+1)[3:].translate(str.maketrans('01','ab'))
                    z = run(t+[b],x)
                    pairs[seen[q]^z,y^z] += 1
                seen[q] = y
            tasks += len(seen)<48
        out['arms'][a] = dict(exact=int(e.sum()),by_seed=e.reshape(3,512).sum(1).tolist(),
            accuracy=np.mean([r[a]['correct'] for r in rows])/128,
            repeated_tasks=tasks,pair_errors=pairs.tolist(),repeats=int(pairs.sum()),
            total_ns=total,local_ns_min_median_max=np.percentile(times,[0,50,100]).tolist())
    ix = np.random.default_rng(358).integers(32,size=(10000,3,32))+np.arange(3)[None,:,None]*32
    for a,b in ('RC','CP','RP'):
        d = exact[a]-exact[b]
        lo,hi = np.quantile(d.reshape(96,16).mean(1)[ix].mean((1,2)),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else
                    'FAIL' if hi<.01 else 'UNCERTAIN')
        out['contrasts'][a+'-'+b] = dict(delta=d.mean(),gains=int(sum(d>0)),
            losses=int(sum(d<0)),unchanged=int(sum(d==0)),lo=lo,hi=hi,decision=decision)
    return out


if __name__=='__main__':
    print(json.dumps(summarize(Path(sys.argv[1])),indent=2))
