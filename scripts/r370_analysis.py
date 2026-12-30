"""Paired cohort bootstrap conditional on recorded schedules."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def summarize(root):
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    result = dict(arms={},tests={})
    for a in 'ARM':
        group = [r[a] for r in rows]
        exact = np.array([int(z['exact']) for z in group])
        result['arms'][a] = dict(by_seed=exact.reshape(3,128).sum(1).tolist(),
            exact=int(exact.sum()),accuracy=sum(z['correct'] for z in group)/49152,
            build_ns=sum(z['build'] for z in group),supply_ns=sum(z['supply'] for z in group))
    ix = np.random.default_rng(370).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for a,k,target in [('A','exact',.05),('A','correct',.01),('M','exact',.05)]:
        d = np.array([int(r[a][k])-int(r['R'][k]) for r in rows])/(128 if k=='correct' else 1)
        lo,hi = np.quantile(d.reshape(24,16).mean(1)[ix].mean((1,2)),[.008,.992])
        status = ('UNCERTAIN' if hi==lo else 'PASS' if lo>=target else
                  'FAIL' if hi<target else 'UNCERTAIN')
        result['tests'][a+'-R_'+k] = dict(delta=d.mean(),lo=lo,hi=hi,status=status,
            gains=int(sum(d>0)),losses=int(sum(d<0)),unchanged=int(sum(d==0)))
    return result


if __name__=='__main__':
    print(json.dumps(summarize(Path(sys.argv[1])),indent=2))
