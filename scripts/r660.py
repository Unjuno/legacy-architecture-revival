"""Variable-size predicate sets. Never infer the answer size from the source file."""
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from r646 import pools,records,sparse,ridge


def features(s):
    ordered = -np.sort(-s)
    k = np.broadcast_to(np.arange(s.shape[1]+1),(len(s),s.shape[1]+1))
    delta = k-s.sum(axis=1,keepdims=True)
    zeros = np.zeros((len(s),1))
    last = np.hstack([zeros,ordered])
    nxt = np.hstack([ordered,zeros])
    return np.stack([k,k*k,np.log1p(k),-abs(delta),-delta**2,last.cumsum(axis=1),
                     last,nxt,last-nxt,-abs(k-(s>.5).sum(axis=1,keepdims=True))],axis=2)


def top(s):
    return np.c_[s.sum(axis=1),-np.sort(-s)[:,:5]]


def conditional(s,y):
    f = features(s)
    flat = f.reshape(-1,f.shape[-1])
    def objective(w):
        logits = (flat@w).reshape(f.shape[:2])
        logp = log_softmax(logits,axis=1)
        loss = -logp[np.arange(len(y)),y].mean()+.0005*(w@w)
        d = np.exp(logp)
        d[np.arange(len(y)),y] -= 1
        return loss,flat.T@d.ravel()/len(y)+.001*w
    return minimize(objective,np.zeros(flat.shape[1]),jac=True,method='L-BFGS-B',options=dict(maxiter=200))


def train(cache):
    initial,_,short,long = pools(cache)
    rows = initial+short+long
    names = sorted({k for r in rows for k in r['labels']})
    assert (len(rows),len(names))==(4055,217)
    y = np.array([[int(k in r['labels']) for k in names] for r in rows])
    start = now()
    x,_,vec = sparse(rows,rows[:1],True)
    k = (x@x.T).toarray()
    mid = now()
    subjects = sorted({r['subject'] for r in rows})
    random.Random(66000).shuffle(subjects)
    folds = np.array([subjects.index(r['subject'])%5 for r in rows])
    cross = np.zeros(y.shape,float)
    for fold in range(5):
        b = folds==fold
        cross[b],_ = ridge(k[~b][:,~b],k[b][:,~b],y[~b])
    scored = now()
    sizes = y.sum(axis=1)
    logistic = make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)).fit(top(cross),sizes)
    learned = now()
    opt = conditional(cross,sizes)
    costs = [mid-start,scored-mid,learned-scored,now()-learned]
    return rows,names,y,x,vec,k,logistic,opt,costs,cross


def evaluation(cache):
    prior = []
    for manifest in ['R637_sources.json','R645_sources.json','R646_sources.json','R658_sources.json']:
        prior.extend(records(cache,manifest))
    texts = {r['norm'] for r in prior}
    facts = {frozenset(r['triples']) for r in prior}
    raw = records(cache,'R660_sources.json')
    return [r for r in raw if r['norm'] not in texts and frozenset(r['triples']) not in facts],len(raw)


def study(cache,out,private):
    train_rows,names,y,x,vec,k,logistic,opt,costs,cross = train(cache)
    assert np.isfinite(opt.fun)
    print('training',costs,opt.message,flush=True)
    dev,total = evaluation(cache)
    print('eligible',len(dev),total,flush=True)
    start = now()
    z = vec.transform([r['text'] for r in dev])
    scores,ready = ridge(k,(z@x.T).toarray(),y)
    fitted = now()
    counts = dict(threshold=(scores>=.5).sum(axis=1),rounded=np.rint(scores.sum(axis=1)).clip(0,len(names)).astype(int))
    counts['capped'] = counts['rounded'].clip(1,3)
    counts['multi'] = logistic.predict(top(scores))
    before = now()
    counts['prefix'] = (features(scores)@opt.x).argmax(axis=1)
    costs.extend([ready-start,fitted-ready,before-fitted,now()-before])
    vocab = names+sorted({k for r in dev for k in r['labels']}-set(names))
    subjects = {r['subject'] for r in train_rows}
    triples = {t for r in train_rows for t in r['triples']}
    groups = sorted({r['subject'] for r in dev})
    order = np.argsort(-scores,axis=1,kind='stable')
    hits = []
    for i,r in enumerate(dev):
        hits.append(dict(id=r['id'],group=groups.index(r['subject']),seen=r['subject'] in subjects,
            overlap=not triples.isdisjoint(r['triples']),gold=sorted(vocab.index(k) for k in r['labels']),
            scores=scores[i].tolist(),counts={name:int(v[i]) for name,v in counts.items()}))
    meta = dict(total=total,train=len(train_rows),vocab=len(names),all_types=len(vocab),
                coefficients=opt.x.tolist(),iterations=opt.nit,success=bool(opt.success),
                message=str(opt.message),loss=opt.fun,fold_size_histogram=np.bincount(y.sum(axis=1)).tolist())
    result = dict(meta=meta,rows=hits)
    if out.exists():
        assert json.loads(out.read_text())['result']==result
    else:
        with out.open('x') as h:
            print(json.dumps(dict(result=result,ns=costs,revision=subprocess.getoutput('git rev-parse HEAD'))),file=h)
    if not private.exists():
        with private.open('xb') as h:
            np.savez(h,cross=cross,y=y)
    print(meta)


if __name__=='__main__':
    study(*map(Path,sys.argv[1:]))
