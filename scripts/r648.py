"""Exact response of a fixed sparse ridge model to support-label interventions."""
from pathlib import Path
import sys
import random
import json
from time import perf_counter_ns as now
import numpy as np
from scipy.linalg import solve
from scipy.sparse import vstack
from r645 import data,read,ROOT,sparse,support,sizes,decode


def study(cache):
    train,test,_,_,_ = data(cache)
    extra = support(cache,test)
    assert [r['id'] for r in extra]==read(ROOT/'results/r645/report.json')['report']['ids']
    source = read(ROOT/'results/r647/report.json')['report']['rows']
    hard,self,gold = [np.array(source[name]['labels']) for name in ('hard','self','projected')]
    different = hard!=self
    strata = [different&(hard==gold),different&(self==gold),different&(self!=gold)&(hard!=gold)]
    assert np.array_equal(np.sum(strata,axis=0),different)
    start = now()
    x,z,vec = sparse(train,test,True)
    x = vstack([x,vec.transform([r['text'] for r in extra])])
    k,l = (x@x.T).toarray(),(z@x.T).toarray()
    # H = centered cross-kernel times inverse, with intercept and centered targets.
    m = k.mean(axis=0)
    centered = k-m-m[:,None]+m.mean()
    cross = l-m-l.mean(axis=1,keepdims=True)+m.mean()
    influence = solve(centered+.1*np.eye(len(k)),cross.T,assume_a='pos').T
    influence += (1-influence.sum(axis=1,keepdims=True))/len(k)
    assert np.allclose(influence.sum(axis=1),1)
    vocab = sorted({k for r in train for k in r['labels']})
    truth = [set(r['labels']) for r in test]
    y = np.array([[int(k in r['labels']) for k in vocab] for r in train])
    eye = np.vstack([np.eye(190),np.zeros(190)])
    initial = influence@np.vstack([y,eye[hard]])
    impact = influence[:,len(train):]
    ready = now()
    rows = {}

    def run(key,mask,labels,reference=None):
        ids = np.flatnonzero(mask)
        score = initial+impact[:,ids]@(eye[labels[ids]]-eye[hard[ids]])
        pred = decode(score,sizes(score))
        if reference:
            assert [np.flatnonzero(r).tolist() for r in pred]==source[reference]['pred']
        hits = [int({vocab[j] for j in np.flatnonzero(r)}==t) for r,t in zip(pred,truth,strict=True)]
        rows[key] = dict(indices=ids.tolist(),changed=int((hard[ids]!=labels[ids]).sum()),
                         exact=sum(hits),hits=hits)
        return np.array(hits)

    for n in range(8):
        mask = np.zeros(len(extra),bool)
        for i,s in enumerate(strata):
            if n&(1<<i):
                mask |= s
        run(str(n),mask,self,{0:'hard',7:'self'}.get(n))
    run('shared',~different&(hard!=gold),gold)
    run('disagree',different,gold)
    run('all',np.ones(len(extra),bool),gold,'projected')
    deltas = []
    for seed in range(64801,64813):
        order = list(range(len(extra)))
        random.Random(seed).shuffle(order)
        uniform = run('uniform'+str(seed),np.isin(np.arange(len(extra)),order[:63]),gold)
        targeted = sorted(order,key=lambda i:not different[i])[:63]
        hits = run('target'+str(seed),np.isin(np.arange(len(extra)),targeted),gold)
        deltas.append(hits-uniform)
    _,group = np.unique([r['group'] for r in test],return_inverse=True)
    totals = np.bincount(group,weights=np.mean(deltas,axis=0))
    weights = np.bincount(group)
    draw = np.random.default_rng(63704).integers(len(weights),size=(10000,len(weights)))
    lo,hi = np.percentile(totals[draw].sum(axis=1)/weights[draw].sum(axis=1),[2.5,97.5])
    status = 'UNCERTAIN' if hi==lo else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
    summary = dict(delta=np.mean(deltas),interval=[lo,hi],status=status)
    for mode in ('uniform','target'):
        summary[mode] = np.mean([[v['changed'],v['exact']] for k,v in rows.items()
                                 if k.startswith(mode)],axis=0).tolist()
    return dict(summary=summary,rows=rows),[ready-start,now()-ready]


if __name__=='__main__':
    cache,out = map(Path,sys.argv[1:])
    report,costs = study(cache)
    if out.exists():
        assert read(out)['report']==report
    else:
        with out.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    print(report['summary'],costs)
    print({k:(v['changed'],v['exact']) for k,v in report['rows'].items() if len(k)<10})
