"""Generate one legal predicate set from ranked slots or optimize additive scores."""
from itertools import combinations,islice
from pathlib import Path
import random
import json
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from r650 import inventory,schema,data,sparse,ridge,scores,ROOT,read

masks = np.array([[int(i in c) for i in range(8)]
                  for n in range(1,4) for c in combinations(range(8),n)])
assert masks.shape==(92,8)


def prepare(source,cache):
    train,test,_,_,_ = data(cache)
    known,novel,desc = inventory(source,cache)
    props = schema(source)
    names = known+novel
    ids = sorted(props)
    n = len(train)
    y = np.array([[int(k in r['labels']) for k in known] for r in train])
    start = now()
    x,z,_ = sparse(train,test)
    gram = (x@x.T).toarray()
    groups = sorted({r['group'] for r in train})
    rng = random.Random(65400)
    rng.shuffle(groups)
    folds = np.array([groups.index(r['group'])%5 for r in train])
    cross = np.zeros(y.shape,float)
    for j in range(5):
        b = folds==j
        cross[b],_ = ridge(gram[~b][:,~b],gram[b][:,~b],y[~b])
    fitted = now()
    full,_ = ridge(gram,(z@x.T).toarray(),y)
    mid = now()
    sims = [v for _,v,_ in islice(scores(cache,known,novel,props,train,test),2)]
    # Map alphabetical DBpedia columns into the joint bank, keeping absent
    # descriptions at zero for legacy names.
    to_bank = np.array([names.index(k) for k in ids])
    cols = np.full(len(names),-1)
    cols[to_bank] = np.arange(len(ids))
    aligned = np.flatnonzero(cols[:190]>=0).tolist()
    assert len(aligned)==123
    rng.shuffle(aligned)
    retrieval = (sims[0]+sims[1])/2
    indexed = now()

    def slots(rows,s,hide):
        old = s.copy()
        old[:,hide] = 0
        count = old.sum(axis=1)
        old[:,hide] = -np.inf
        best = np.argsort(-old,axis=1,kind='stable')[:,:5]
        score = retrieval[rows].copy()
        score[:,(to_bank<190)&~np.isin(to_bank,hide)] = -np.inf
        new = np.argsort(-score,axis=1,kind='stable')[:,:3]
        bank = np.c_[best,to_bank[new]]
        assert (np.diff(np.sort(bank,axis=1),axis=1)>0).all()
        a = np.arange(len(s))[:,None]
        features = np.c_[count,old[a,best],score[a,new]]
        for sim in sims:
            features = np.c_[features,np.where(cols[bank]>=0,sim[rows][a,cols[bank]],0)]
        return bank,features

    examples,targets = [],[]
    valid = []
    for j in range(5):
        bank,features = slots(slice(0,n),cross,aligned[j::5])
        hits = np.array([[int(names[k] in r['labels']) for k in v] for r,v in zip(train,bank)])
        ok = hits.sum(axis=1)==y.sum(axis=1)
        valid.append(int(ok.sum()))
        examples.append(features[ok])
        targets.append(hits[ok])
    x = np.vstack(examples)
    target = np.vstack(targets)
    ready = now()
    bank,query = slots(slice(n,None),full,[])
    end = now()
    original = [sorted(v[:size]) for v,size in zip(bank,np.rint(full.sum(axis=1)).clip(1,3).astype(int))]
    assert original==read(ROOT/'results/r642/report.json')['report']['sparse']['learned']['ids']
    meta = dict(valid=valid,ns=[fitted-start,mid-fitted,indexed-mid,ready-indexed,end-ready])
    return x,target,query,bank,names,test,meta


def additive(x,y,z):
    start = now()
    models = [LogisticRegression(max_iter=1000).fit(x,t) for t in y.T]
    size = LogisticRegression(max_iter=1000).fit(x,y.sum(axis=1))
    assert size.classes_.tolist()==[1,2,3]
    mid = now()
    logits = np.column_stack([m.decision_function(z) for m in models])
    bonus = size.predict_log_proba(z)
    choices = (logits@masks.T+bonus[:,masks.sum(axis=1)-1]).argmax(axis=1)
    end = now()
    return choices,dict(ns=[mid-start,end-mid],logits=logits.tolist(),bonus=bonus.tolist())


def direct(x,y,z,seed,limit=150):
    start = now()
    rng = np.random.default_rng(seed)
    idx = {tuple(m):i for i,m in enumerate(masks)}
    labels = np.array([idx[tuple(row)] for row in y])
    dims = [x.shape[1],32,92] if seed else [x.shape[1],92]
    shapes = [(a+1,b) for a,b in zip(dims,dims[1:])]
    init = [np.r_[rng.normal(0,1/np.sqrt(a-1),(a-1,b)),np.zeros((1,b))] for a,b in shapes]
    cuts = np.cumsum([w.size for w in init])[:-1]

    def forward(v,data):
        w = [p.reshape(shape) for p,shape in zip(np.split(v,cuts),shapes)]
        h = np.tanh(data@w[0][:-1]+w[0][-1]) if seed else data
        return h@w[-1][:-1]+w[-1][-1],h,w

    def objective(v):
        logits,h,w = forward(v,x)
        logp = log_softmax(logits,axis=1)
        loss = -logp[np.arange(len(x)),labels].mean()+.0005*sum((p[:-1]**2).sum() for p in w)
        delta = np.exp(logp)
        delta[np.arange(len(x)),labels] -= 1
        delta /= len(x)
        grads = [np.r_[h.T@delta+.001*w[-1][:-1],delta.sum(axis=0,keepdims=True)]]
        if seed:
            d = (delta@w[-1][:-1].T)*(1-h*h)
            grads.insert(0,np.r_[x.T@d+.001*w[0][:-1],d.sum(axis=0,keepdims=True)])
        return loss,np.concatenate([a.ravel() for a in grads])

    fit = minimize(objective,np.concatenate([a.ravel() for a in init]),jac=True,method='L-BFGS-B',
                   options=dict(maxiter=limit))
    mid = now()
    choices = forward(fit.x,z)[0].argmax(axis=1)
    end = now()
    return choices,dict(ns=[mid-start,end-mid],iterations=fit.nit,success=bool(fit.success),
                        message=str(fit.message),loss=float(fit.fun))


def run(source,cache,path,limit=150):
    x,y,z,bank,names,test,meta = prepare(source,cache)
    scaler = StandardScaler().fit(x)
    x,z = scaler.transform(x),scaler.transform(z)
    runs = {}
    for seed in [-1,0,*range(65401,65406)]:
        choices,info = additive(x,y,z) if seed==-1 else direct(x,y,z,seed,limit)
        key = {-1:'additive',0:'linear'}.get(seed,str(seed))
        runs[key] = dict(choices=choices.tolist(),**info)
    unknown = sorted({k for r in test for k in r['labels']}-set(names))
    gold = [[(names+unknown).index(k) for k in r['labels']] for r in test]
    report = dict(meta=meta,runs=runs,gold=gold,bank=bank.tolist(),groups=[r['group'] for r in test])
    if path.exists():
        ref = read(path)
        for k in runs:
            assert ref['runs'][k]['choices']==runs[k]['choices']
        assert ref['bank']==report['bank'] and ref['gold']==gold
    else:
        with path.open('x') as f:
            print(json.dumps(report),file=f)
    print(meta)
    for name,r in runs.items():
        print(name,r['ns'],r.get('iterations'),r.get('success'))


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
