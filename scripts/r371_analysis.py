"""Summed costs with paired cohort bootstrap for ratio and differences."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np


def report(root,cycle=371):
    setup = json.loads((root/'meta.json').read_text())['setup']
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==384
    result = dict(arms={},tests={})
    data = {}
    for a in {371:'ABF',372:'ADF',373:'AGF',374:'AFBGRM'}[cycle]:
        z = [r[a] for r in rows]
        exact = np.array([int(v['exact']) for v in z])
        local = np.array([sum(v[k] for k in ('supply','weight','build','execute')) for v in z])
        total = local+np.array([r.get('cal',0) for r in rows])
        data[a] = dict(exact=exact,accuracy=np.array([v['correct'] for v in z])/128,time=total)
        result['arms'][a] = dict(exact=int(exact.sum()),by_seed=exact.reshape(3,128).sum(1).tolist(),
            accuracy=data[a]['accuracy'].mean(),total_ns=int(total.sum()+setup),
            local_ns_min_median_max=np.percentile(local,[0,50,100]).tolist(),
            **{k+'_ns':sum(v[k] for v in z) for k in ('supply','acquire','build','weight','execute')})
    ix = np.random.default_rng(cycle).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    tests = [('A','F','exact',.05),('A','F','accuracy',.01),
                         ('B','A','accuracy',-.01),('B','A','time',.10)]
    if cycle>=372:
        arm = 'D' if cycle==372 else 'G'
        tests = [(arm,'F','exact',.05),(arm,'A','accuracy',-.01),(arm,'A','time',.10)]
    bounds = [.008,.992] if cycle>=372 else [.006,.994]
    if cycle==374:
        bounds = [.005,.995]
        tests = [('B','F','exact',.05),('M','R','exact',.05),('M','G','exact',.05),
                 ('M','A','accuracy',-.01),('M','A','time',.10)]
    for a,b,k,target in tests:
        x,y = data[a][k],data[b][k]
        def sample(v):
            return v.reshape(24,16).sum(1)[ix].sum((1,2))
        if k=='time':
            point = 1-(x.sum()+setup)/(y.sum()+setup)
            draws = 1-(sample(x)+setup)/(sample(y)+setup)
        else:
            point = (x-y).mean()
            draws = sample(x-y)/384
        lo,hi = np.quantile(draws,bounds)
        status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=target else
                  'FAIL' if hi<target else 'UNCERTAIN')
        e = data[a]['exact']-data[b]['exact']
        result['tests'][a+'-'+b+'_'+k] = dict(delta=point,lo=lo,hi=hi,status=status,
            exact_gains=int(sum(e>0)),exact_losses=int(sum(e<0)),exact_same=int(sum(e==0)))
    return result


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
