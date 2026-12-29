"""R661 matched projection, preserving separate solves for the R662 identity test."""
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
import joblib
import numpy as np
from scipy.linalg import solve
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from r621 import ROOT
from r639 import load_dense
from r660 import evaluation,pools,sparse,top


def coefficients(k,a,y,lam=.1,mu=.1,beta=2.):
    m = k.mean(axis=0)
    kc = k-m-m[:,None]+m.mean()
    ac = a-a.mean(axis=0)
    yc = y-y.mean(axis=0)
    start = now()
    direct = solve(kc+lam*np.eye(len(k)),yc,assume_a='pos')
    step = now()
    teacher = solve(kc+beta*ac@ac.T+lam*np.eye(len(k)),yc,assume_a='pos')
    wd = beta*ac.T@teacher
    fitted = now()
    projection = solve(kc+mu*np.eye(len(k)),ac,assume_a='pos')
    student = teacher+projection@wd
    times = [step-start,fitted-step,now()-fitted]
    return dict(direct=direct,fusion=teacher,student=student),wd,projection,times


def estimate(k,l,a,b,y):
    dual,wd,projection,times = coefficients(k,a,y)
    m = k.mean(axis=0)
    cross = l-m-l.mean(axis=1,keepdims=True)+m.mean()
    base = y.mean(axis=0)
    result = {arm:cross@d+base for arm,d in dual.items()}
    sequential = result['fusion']+(cross@projection)@wd
    result['fusion'] += (b-a.mean(axis=0))@wd
    def diff(u,v):
        return float(np.abs(u-v).max())
    errors = dict(dual=diff(dual['student'],dual['direct']),
                  scores=diff(result['student'],result['direct']),
                  sequential=diff(sequential,result['student']))
    assert errors['dual']<1e-7 and max(errors['scores'],errors['sequential'])<1e-8
    return result,dual,wd,times,errors


def fit(cache,local,out):
    start = now()
    init,_,short,long = pools(cache)
    train = init+short+long
    dev,_ = evaluation(cache)
    ref = json.loads((ROOT/'results/r660/run.json').read_text())['result']['rows']
    assert [v['id'] for v in dev]==[v['id'] for v in ref]
    names = sorted({k for r in train for k in r['labels']})
    y = np.array([[int(k in r['labels']) for k in names] for r in train])
    x,z,vec = sparse(train,dev,True)
    k,l = (x@x.T).toarray(),(z@x.T).toarray()
    a = np.vstack([load_dense(cache,p,len(rows)) for p,rows in
                   [('train',init),('r647_',short),('r661long',long)]])
    b = load_dense(cache,'r661dev',len(dev))
    assert np.allclose(np.linalg.norm(np.vstack([a,b]),axis=1),1)
    groups = sorted({r['subject'] for r in train})
    random.Random(66000).shuffle(groups)
    fold = np.array([groups.index(r['subject'])%5 for r in train])
    arms = ['direct','fusion','student']
    cross = {name:np.zeros(y.shape,float) for name in arms}
    report = dict(prep_ns=now()-start,solves=[],errors=[],arms={})
    for j in range(5):
        mask = fold==j
        pred,_,_,times,errors = estimate(k[~mask][:,~mask],k[mask][:,~mask],a[~mask],a[mask],y[~mask])
        report['solves'].append(times)
        report['errors'].append(errors)
        for name in arms:
            cross[name][mask] = pred[name]
    pred,dual,wd,times,errors = estimate(k,l,a,b,y)
    report['solves'].append(times)
    report['errors'].append(errors)
    assert np.allclose(pred['direct'],[v['scores'] for v in ref],atol=1e-8,rtol=0)
    local.mkdir()
    (local/'vocab').write_text(json.dumps(names))
    (local/'texts').write_text(json.dumps([r['text'] for r in train[:32]+dev]))
    joblib.dump(vec,local/'vec')
    for label in arms+['mlp66101','mlp66102','mlp66103']:
        mlp = label.startswith('mlp')
        arm = 'direct' if mlp else label
        start = now()
        model = MLPClassifier(hidden_layer_sizes=(32,),max_iter=100,n_iter_no_change=101,
                              random_state=int(label[3:])) if mlp else LogisticRegression(max_iter=1000)
        head = make_pipeline(StandardScaler(),model).fit(top(cross[arm]),y.sum(axis=1))
        mid = now()
        scores = pred[arm]
        count = head.predict(top(scores))
        indices = [sorted(np.argsort(-v,kind='stable')[:h].tolist()) for v,h in zip(scores,count)]
        report['arms'][label] = dict(ids=indices,ns=[mid-start,now()-mid],iterations=int(np.max(model.n_iter_)))
        if arm=='direct' and not mlp:
            assert count.tolist()==[v['counts']['multi'] for v in ref]
        if mlp:
            continue
        start = now()
        d = dual[arm]-dual[arm].mean(axis=0)
        w = x.T@d
        dense = wd if arm=='fusion' else np.empty((0,len(names)))
        bias = y.mean(axis=0)-k.mean(axis=0)@d
        if arm=='fusion':
            bias -= a.mean(axis=0)@wd
        replay = z@w+bias
        if arm=='fusion':
            replay += b@wd
        assert np.allclose(scores,replay,atol=1e-8,rtol=0)
        joblib.dump(head,local/(arm+'.head'))
        np.savez(local/(arm+'.npz'),w=w,wd=dense,bias=bias)
        report['arms'][label]['compile_ns'] = now()-start
    with out.open('x') as f:
        print(json.dumps(report),file=f)
    print(report['errors'])


if __name__=='__main__':
    fit(*map(Path,sys.argv[1:]))
