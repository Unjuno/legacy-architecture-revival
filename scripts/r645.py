"""Append training facts to a sparse kernel system. Never select by test predicate."""
from pathlib import Path
from time import perf_counter_ns as now
import sys
import json
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.sparse import vstack
from evaluate_r638 import data,sparse,ridge
from r637 import ROOT,records
from check_r638 import contrast,read


def support(cache,test):
    raw = records(cache,'R645_sources.json')
    subjects = {r['subject'] for r in test}
    seen = {k for r in test for k in [r['norm'],*r['triples']]}
    eligible = []
    for r in raw:
        assert len(r['triples'])==1
        keys = [r['norm'],*r['triples']]
        if r['subject'] not in subjects and seen.isdisjoint(keys):
            eligible.append(r)
            seen.update(keys)
    return eligible


def append(k,l,y,n):
    # Solve for inverse times [labels, ones]. The intercept enforces zero column sums.
    start = now()
    m = k+.1*np.eye(len(k))
    rhs = np.c_[y,np.ones(len(y))]
    factor = cho_factor(m[:n,:n])
    first = cho_solve(factor,rhs[:n])
    update = now()
    b = m[:n,n:]
    cross = cho_solve(factor,b)
    schur = m[n:,n:]-b.T@cross
    bottom = cho_solve(cho_factor(schur),rhs[n:]-b.T@first)
    solution = np.vstack([first-cross@bottom,bottom])
    bias = solution[:,:-1].sum(axis=0)/solution[:,-1].sum()
    dual = solution[:,:-1]-solution[:,[-1]]*bias
    score = now()
    result = l@dual+bias
    return result,[update-start,score-update,now()-score]


def decode(s,count):
    rank = np.argsort(-s,axis=1,kind='stable').argsort(axis=1)
    return rank<count[:,None]


def sizes(s):
    return np.rint(s.sum(axis=1)).clip(1,3).astype(int)


def evaluate(cache):
    train,test,_,_,_ = data(cache)
    start = now()
    extra = support(cache,test)
    costs = dict(filter=now()-start)
    base = sorted({p for r in train for p in r['labels']})
    combined = train+extra
    vocab = sorted({p for r in combined for p in r['labels']})
    old = [vocab.index(k) for k in base]
    y = np.array([[int(k in r['labels']) for k in vocab] for r in combined])
    start = now()
    x,z,vec = sparse(train,test,True)
    mid = now()
    x = vstack([x,vec.transform([r['text'] for r in extra])])
    end = now()
    k,l = (x@x.T).toarray(),(z@x.T).toarray()
    costs['features_and_grams'] = [mid-start,end-mid,now()-end]
    n = len(train)
    raw,_ = ridge(k[:n,:n],l[:,:n],y[:n,old])
    prior = read(ROOT/'results/r642/report.json')['report']['sparse']['learned']['ids']
    assert [np.flatnonzero(r).tolist() for r in decode(raw,sizes(raw))]==prior
    scores,costs['incremental'] = append(k,l,y,n)
    start = now()
    ref,mid = ridge(k,l,y)
    costs['refit'] = [mid-start,now()-mid]
    assert np.allclose(scores,ref,atol=1e-9,rtol=0)
    assert np.array_equal(decode(scores,sizes(scores)),decode(ref,sizes(ref)))
    start = now()
    a,b,_ = sparse(combined,test)
    fresh,_ = ridge((a@a.T).toarray(),(b@a.T).toarray(),y)
    costs['fresh'] = now()-start
    def lift(values):
        out = np.zeros(scores.shape,bool)
        out[:,old] = values
        return out
    before,after = sizes(raw),sizes(scores)
    preds = dict(base=lift(decode(raw,before)),old_only=lift(decode(scores[:,old],before)),
                 expanded_old_size=decode(scores,before),expanded=decode(scores,after),
                 base_new_size=lift(decode(raw,after)),fresh=decode(fresh,sizes(fresh)))
    unknown = sorted({p for r in test for p in r['labels']}-set(vocab))
    truth = np.array([[p in r['labels'] for p in vocab+unknown] for r in test])
    seen = np.zeros(truth.shape[1],bool)
    seen[old] = True
    unseen = truth[:,~seen].any(axis=1)
    assert unseen.sum()==78
    groups = [r['group'] for r in test]
    summary = dict(support=len(extra),classes=len(vocab),uncovered=len(unknown),
                   ceiling=int((~truth[:,len(vocab):].any(axis=1)).sum()),max_error=float(abs(scores-ref).max()))
    pred = {k:np.pad(v,((0,0),(0,len(unknown)))) for k,v in preds.items()}
    for name,p in pred.items():
        ok = (p==truth).all(axis=1)
        summary[name] = dict(exact=int(ok.sum()),novel_exact=int(ok[unseen].sum()),
                             novel_hits=int((p[:,~seen]&truth[:,~seen]).sum()),
                             novel_emitted=int(p[:,~seen].sum()),mean_size=p.sum(axis=1).mean(),
                             micro_f1=2*(p&truth).sum()/(p.sum()+truth.sum()))
    summary['primary'] = contrast(truth,pred['expanded'],pred['base'],groups)
    r = summary['primary']
    lo,hi = r['interval']
    r['status'] = 'UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
    def indices(v):
        return [np.flatnonzero(row).tolist() for row in v]
    return dict(summary=summary,ids=[r['id'] for r in extra],old=old,gold=indices(truth),
                outputs={k:indices(v) for k,v in pred.items()}),costs


if __name__=='__main__':
    cache,path = map(Path,sys.argv[1:])
    report,costs = evaluate(cache)
    if path.exists():
        assert read(path)['report']==report
    else:
        with path.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    print(report['summary'],costs)
