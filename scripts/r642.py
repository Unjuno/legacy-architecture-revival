"""Recover full predicate sets. Unknown gold labels are always retained in scoring."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from evaluate_r638 import data,sparse,ridge
from check_r638 import contrast
from r639 import load_dense


def evaluate(cache):
    train,test,_,_,_ = data(cache)
    train_vocab = sorted({k for r in train for k in r['labels']})
    unknown = sorted({k for r in test for k in r['labels']}-set(train_vocab))
    vocab = train_vocab+unknown
    y = np.array([[int(k in r['labels']) for k in train_vocab] for r in train])
    t = np.array([[int(k in r['labels']) for k in vocab] for r in test])
    groups = [r['group'] for r in test]
    x,z,vec_ns = sparse(train,test)
    a,b = load_dense(cache,'train',len(train)),load_dense(cache,'test',len(test))
    fit = dict(vectorize=vec_ns)
    start = now()
    k,l = (x@x.T).toarray(),(z@x.T).toarray()
    fit['sparse_kernel'] = now()-start
    report = dict(unknown=len(unknown),gold=[np.flatnonzero(r).tolist() for r in t])
    assert len(train_vocab)==190 and t[:,190:].any(axis=1).sum()==78
    for name in ('sparse','fusion'):
        start = now()
        if name=='fusion':
            k,l = k+2*a@a.T,l+2*b@a.T
        scores,mid = ridge(k,l,np.c_[y,y.sum(axis=1)])
        fit[name] = [mid-start,now()-mid]
        s,c = scores[:,:-1],scores[:,-1]
        assert np.allclose(s.sum(axis=1),c)
        order = np.argsort(-s,axis=1,kind='stable')
        rank = order.argsort(axis=1)
        predicted = np.rint(c).clip(1,3).astype(int)
        masks = dict(threshold=s>=.5,two=rank<2,learned=rank<predicted[:,None],
                     oracle=rank<t.sum(axis=1)[:,None])
        rows = {}
        preds = {}
        for mode,mask in masks.items():
            p = np.pad(mask,((0,0),(0,len(unknown))))
            preds[mode] = p
            rows[mode] = dict(exact=int((p==t).all(axis=1).sum()),
                       micro_f1=2*(p*t).sum()/(p.sum()+t.sum()),
                       size=int((p.sum(axis=1)==t.sum(axis=1)).sum()),
                       ids=[np.flatnonzero(r).tolist() for r in p])
        assert np.array_equal((preds['oracle']==t).all(axis=1),
                              np.logical_or.reduce([(np.pad(rank<n,((0,0),(0,len(unknown))))==t).all(axis=1)
                                                    for n in (1,2,3)]))
        for mode in ('threshold','two'):
            r = contrast(t,preds['learned'],preds[mode],groups)
            lo,hi = r['interval']
            r['status'] = 'descriptive' if mode=='two' or name=='fusion' else (
                'UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN')
            rows['vs_'+mode] = r
        report[name] = rows
    return report,fit


if __name__=='__main__':
    cache,out = map(Path,sys.argv[1:])
    report,fit = evaluate(cache)
    if out.exists():
        assert json.loads(out.read_text())['report']==report
    else:
        with out.open('x') as f:
            print(json.dumps(dict(report=report,ns=fit)),file=f)
    for name in ('sparse','fusion'):
        for k,v in report[name].items():
            print(name,k,{a:b for a,b in v.items() if a!='ids'})
