"""Schema-free training and constrained decoding using sparse scores only."""
from itertools import combinations
import random
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from r621 import ROOT
from evaluate_r638 import data,ridge,sparse
from r651 import compare


def prepare(cache):
    train,test,_,_,_ = data(cache)
    known = sorted({k for r in train for k in r['labels']})
    y = np.array([[int(k in r['labels']) for k in known] for r in train])
    x,z,vec = sparse(train,test,True)
    gram = (x@x.T).toarray()
    groups = sorted({r['group'] for r in train})
    random.Random(65400).shuffle(groups)
    folds = np.array([groups.index(r['group'])%5 for r in train])
    cross = np.zeros(y.shape,float)
    for j in range(5):
        b = folds==j
        cross[b],_ = ridge(gram[~b][:,~b],gram[b][:,~b],y[~b])
    pred,_ = ridge(gram,(z@x.T).toarray(),y)
    return train,test,known,y,cross,pred


def geometry(s):
    ids = np.argsort(-s,axis=1,kind='stable')[:,:5]
    return ids,np.c_[s.sum(axis=1),np.take_along_axis(s,ids,axis=1)]


def fit(x,hits,sizes):
    scaler = StandardScaler().fit(x)
    x = scaler.transform(x)
    nets = [LogisticRegression(max_iter=1000).fit(x,t) for t in hits.T]
    count = LogisticRegression(max_iter=1000).fit(x,sizes)
    assert count.classes_.tolist()==[1,2,3]
    return scaler,nets,count


def predict(model,x):
    scaler,nets,count = model
    x = scaler.transform(x)
    weight = np.column_stack([m.decision_function(x) for m in nets])
    bonus = count.predict_log_proba(x)
    order = np.argsort(-weight,axis=1,kind='stable')[:,:3]
    size = (np.take_along_axis(weight,order,axis=1).cumsum(axis=1)+bonus).argmax(axis=1)+1
    return order,size,weight,bonus


def study(cache):
    start = now()
    _,test,names,y,cross,pred = prepare(cache)
    ids,x = geometry(cross)
    bank,q = geometry(pred)
    hits = np.take_along_axis(y,ids,axis=1)
    sizes = y.sum(axis=1)
    valid = hits.sum(axis=1)==sizes
    times = dict(prepare=now()-start)
    ref = json.loads((ROOT/'results/r655/report.json').read_text())['hits']['full_full']
    full = json.loads((ROOT/'results/r654/runs.json').read_text())
    assert np.array_equal(np.array(full['bank'])[:,:5],bank)
    report = dict(valid=int(valid.sum()),arms={})
    for mode,mask in [('valid',valid),('all',np.ones(len(y),bool))]:
        start = now()
        model = fit(x[mask],hits[mask],sizes[mask])
        mid = now()
        order,n,w,b = predict(model,q)
        times[mode] = [mid-start,now()-mid]
        for a,size,v,g in zip(order,n,w,b,strict=True):
            best = max(sum(v[j] for j in c)+g[r-1] for r in (1,2,3) for c in combinations(range(5),r))
            assert abs(best-v[a[:size]].sum()-g[size-1])<1e-9
        for key,sel,lengths in [(mode,order,n),(mode+'_size',np.tile(np.arange(3),(len(q),1)),b.argmax(axis=1)+1)]:
            answers = [sorted(row[o[:k]].tolist()) for row,o,k in zip(bank,sel,lengths,strict=True)]
            correct = np.array([{names[i] for i in row}==set(t['labels']) for row,t in zip(answers,test)],int)
            d = correct-ref
            stats = compare([d],[t['group'] for t in test])
            lo,hi = stats['interval']
            stats['status'] = 'descriptive' if key!='valid' else ('UNCERTAIN' if lo==hi else
                'PASS' if lo>=-.01 else 'FAIL' if hi<-.01 else 'UNCERTAIN')
            stats.update(exact=int(correct.sum()),gains=int((d==1).sum()),losses=int((d==-1).sum()))
            report['arms'][key] = dict(summary=stats,ids=answers)
    return report,times


if __name__=='__main__':
    cache,path = map(Path,sys.argv[1:])
    report,costs = study(cache)
    if path.exists():
        assert json.loads(path.read_text())['report']==report
    else:
        with path.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    print(report['valid'],costs)
    for k,r in report['arms'].items():
        print(k,r['summary'])
