"""Select between frozen proposals using nested out-of-fold supervision."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from r660 import top, make_pipeline, StandardScaler, LogisticRegression
from r667 import cosine, feature
from r665 import save


def model():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))


def inputs(s, bank):
    ids = np.argsort(-s, axis=1, kind='stable')[:,:16]
    v = np.take_along_axis(s, ids, axis=1)
    ones = np.ones_like(v)
    f = [v, ones*np.arange(16), ones*s.sum(1,keepdims=True),
         np.c_[v[:,0],v[:,:-1]], np.c_[v[:,1:],np.zeros(len(v))], ones*v[:,:1]]
    f.extend(feature(ids,v,cosine(bank.T.astype(float))))
    return ids, np.stack(f,axis=2)


def propose(y, folds, scores, test):
    ids = np.empty((len(y),16),int)
    f = np.empty((len(y),16,8))
    for j in np.unique(folds):
        selected = folds==j
        ids[selected],f[selected] = inputs(scores[selected],y[~selected])
    targets = np.take_along_axis(y,ids,axis=1)
    co = model().fit(f.reshape(-1,8),targets.ravel())
    size = model().fit(top(scores),y.sum(1))
    assert max(co[-1].n_iter_[0],size[-1].n_iter_[0])<1000
    order, features = inputs(test,y)
    logits = co.decision_function(features.reshape(-1,8)).reshape(-1,16)
    probs = size.predict_proba(top(test))
    n = size.classes_[probs.argmax(1)]
    a = np.arange(16)<n[:,None]
    b = logits>0
    v = features[:,:,0]
    i = np.arange(len(v))
    gate = np.c_[test.sum(1),v[:,0],n,b.sum(1),(a!=b).sum(1),v[i,n-1]-v[i,n],
                 probs.max(1),abs(logits).min(1),(abs(logits)*(a!=b)).sum(1)]
    def sets(mask):
        return [sorted(row[m].tolist()) for row,m in zip(order,mask)]
    return gate,sets(a),sets(b)


def read(path):
    return json.loads(Path(path).read_text())


def study(pair,private):
    fold,y = pair['fold'],pair['y']
    assert np.array_equal(y,private['y'])
    cross = private['cross']
    gates = np.empty((len(y),9))
    outcome = np.zeros(len(y),int)
    costs = []
    for j in range(5):
        start = now()
        held = fold==j
        scores = np.zeros_like(cross)
        for k in range(5):
            if j!=k:
                scores[fold==k] = pair[f'f{j}{k}']
        gates[held],a,b = propose(y[~held],fold[~held],scores[~held],cross[held])
        gold = [np.flatnonzero(r).tolist() for r in y[held]]
        outcome[held] = [int(v==g)-int(u==g) for u,v,g in zip(a,b,gold,strict=True)]
        costs.append(now()-start)
    rows = read('results/r660/run.json')['result']['rows']
    test = np.array([r['scores'] for r in rows])
    start = now()
    x,a,b = propose(y,fold,cross,test)
    assert a==read('results/r661/runs.json')['arms']['direct']['ids']
    assert b==read('results/r667/run.json')['arms']['co']
    costs.append(now()-start)
    result = dict(pair_ns=pair['costs'].tolist(),proposal_ns=costs,train=outcome.tolist(),arms={})
    keep = outcome!=0
    for seed in [0,66801,66802,66803]:
        labels = outcome[keep]
        if seed:
            labels = np.random.default_rng(seed).permutation(labels)
        start = now()
        classifier = model().fit(gates[keep],labels)
        mid = now()
        p = classifier.predict_proba(x)[:,1]
        pred = [v if t>.5 else u for t,u,v in zip(p,a,b)]
        result['arms'][str(seed)] = dict(ns=[mid-start,now()-mid],p=p.tolist(),ids=pred)
    return result


if __name__=='__main__':
    with np.load(sys.argv[1]) as pair, np.load(sys.argv[2]) as private:
        save(Path(sys.argv[3]),study(pair,private))
