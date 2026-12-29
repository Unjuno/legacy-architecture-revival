"""Break the R662 identity, with row shuffling as a negative control."""
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from r661 import ROOT,load_dense,evaluation,pools,sparse,top,coefficients


def study(cache,seed):
    start = now()
    init,_,short,long = pools(cache)
    train = init+short+long
    dev,_ = evaluation(cache)
    ref = json.loads((ROOT/'results/r660/run.json').read_text())['result']['rows']
    assert [v['id'] for v in dev]==[v['id'] for v in ref]
    names = sorted({k for r in train for k in r['labels']})
    y = np.array([[int(k in r['labels']) for k in names] for r in train])
    x,z,_ = sparse(train,dev,True)
    k,l = (x@x.T).toarray(),(z@x.T).toarray()
    a = np.vstack([load_dense(cache,p,len(rows)) for p,rows in
                   [('train',init),('r647_',short),('r661long',long)]])
    groups = sorted({r['subject'] for r in train})
    random.Random(66000).shuffle(groups)
    fold = np.array([groups.index(r['subject'])%5 for r in train])
    cross = np.zeros(y.shape,float)
    costs,errors = [],[]
    prep = now()-start
    for j in range(6):
        fit = fold!=j
        bank = a[fit]
        if seed:
            bank = np.random.default_rng(seed+10*j).permutation(bank)
        gram = k[fit][:,fit]
        dual,w,p,t = coefficients(gram,bank,y[fit],mu=1.)
        costs.append(t)
        query = x[~fit] if j<5 else z
        q = k[~fit][:,fit] if j<5 else l
        q = q-q.mean(1,keepdims=True)-gram.mean(0)+gram.mean()
        pred = q@dual['student']+y[fit].mean(0)
        def project(u):
            coef = x[fit].T@(u-u.mean(0))
            return query@coef-(x[fit]@coef).mean(0)
        replay = project(dual['fusion'])+project(p)@w+y[fit].mean(0)
        err = abs(pred-replay).max()
        assert err<1e-8
        errors.append(err)
        if j<5:
            cross[~fit] = pred
    mid = now()
    head = make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000))
    counts = head.fit(top(cross),y.sum(1)).predict(top(pred))
    ids = [sorted(np.argsort(-v,kind='stable')[:n].tolist()) for v,n in zip(pred,counts)]
    return dict(seed=seed,ids=ids,prep_ns=prep,solves=costs,errors=errors,
                deviation=abs(pred-np.array([v['scores'] for v in ref])).max(),
                head_ns=now()-mid,total_ns=now()-start)


if __name__=='__main__':
    result = study(Path(sys.argv[1]),int(sys.argv[2]))
    with Path(sys.argv[3]).open('x') as f:
        print(json.dumps(result),file=f)
