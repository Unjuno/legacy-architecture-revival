"""Offline only. Build primal decoders and check every output against dual scores."""
import json
import random
import sys
from pathlib import Path
from time import perf_counter_ns as now
import numpy as np
from scipy.linalg import solve
import joblib
from evaluate_r638 import data,sparse,ridge
from check_r638 import read,summarize,contrast,publish


def load_dense(cache,part,n):
    return np.vstack([np.load(cache/f'{part}{i}.npy') for i in range(0,n,32)]).astype(float)


def compile_models(cache,root,out,local):
    out.mkdir()
    local.mkdir()
    train,test,vocab,y,t = data(cache)
    x,z,vec = sparse(train,test,True)
    a,b = load_dense(cache,'train',len(train)),load_dense(cache,'test',len(test))
    start = now()
    ks,ls = (x@x.T).toarray(),(z@x.T).toarray()
    k,l = ks+2*a@a.T,ls+2*b@a.T
    gram = now()-start
    start = now()
    groups = sorted({r['group'] for r in train})
    random.Random(63900).shuffle(groups)
    ids = np.array([groups.index(r['group'])%5 for r in train])
    soft = np.zeros(y.shape)
    for fold in range(5):
        mask = ids==fold
        assert mask.any()
        scores,_ = ridge(k[~mask][:,~mask],k[mask][:,~mask],y[~mask])
        soft[mask] = scores.clip(0,1)
    oof = now()-start
    joblib.dump(vec,local/'vectorizer')
    report = dict(gram_ns=gram,oof_ns=oof,folds=ids.tolist())
    for name,targets in [('sparse',y),('fusion',y),('mixed',(y+soft)/2),('soft',soft)]:
        start = now()
        full = name=='fusion'
        kernel = k if full else ks
        m = kernel.mean(axis=0)
        centered = kernel-m-m[:,None]+m.mean()
        dual = solve(centered+.1*np.eye(len(train)),targets-targets.mean(axis=0),assume_a='pos')
        dual -= dual.mean(axis=0)
        bias = targets.mean(axis=0)-m@dual
        w = x.T@dual
        wd = 2*a.T@dual if full else np.empty((0,16))
        fit = now()-start
        np.savez(local/(name+'.npz'),w=w,wd=wd,bias=bias)
        pred = z@w+bias
        if full:
            pred += b@wd
        ref,_ = ridge(kernel,l if full else ls,targets)
        assert np.allclose(pred,ref,atol=1e-9)
        labels = (pred>=.5).astype(int).tolist()
        if name in ('sparse','fusion'):
            assert labels==read(root/(name+'.json'))['pred']
        report[name] = dict(pred=labels,fit_ns=fit,error=float(np.abs(pred-ref).max()))
    with (out/'models.json').open('x') as f:
        print(json.dumps(report),file=f)


def audit(root,out):
    info = read(root/'targets.json')
    models = read(out/'models.json')
    y,t = np.array(info['train']),np.array(info['truth'])
    p = {name:np.array(models[name]['pred']) for name in ('sparse','fusion','soft','mixed')}
    result = {name:summarize(t,y,pred) for name,pred in p.items()}
    result['primary'] = contrast(t,p['mixed'],p['fusion'],info['groups'])
    publish(out/'report.json',result)


if __name__=='__main__':
    cache,root,out,local = map(Path,sys.argv[1:])
    if not out.exists():
        compile_models(cache,root,out,local)
    audit(root,out)
