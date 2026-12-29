"""Fit closed-bank teachers on the original R638 training set only."""
from pathlib import Path
import sys
from time import perf_counter_ns as now
import json
import numpy as np
from scipy.sparse import vstack
from r645 import support,data,read,ROOT,ridge,sparse,decode,sizes,contrast
from r639 import load_dense


def teach(cache,x,e,y):
    a = load_dense(cache,'train',len(y))
    b = load_dense(cache,'r647_',e.shape[0])
    assert np.allclose(np.linalg.norm(b,axis=1),1)
    start = now()
    k,l = (x@x.T).toarray(),(e@x.T).toarray()
    raw,_ = ridge(k,l,y)
    mid = now()
    scores,_ = ridge(k+2*a@a.T,l+2*b@a.T,y)
    fused = scores.argmax(axis=1)
    targets = dict(hard=np.eye(y.shape[1])[fused],self=np.eye(y.shape[1])[raw.argmax(axis=1)])
    pos = scores.clip(min=0)
    pos[pos.sum(axis=1)==0] = 1
    targets['soft'] = pos/pos.sum(axis=1,keepdims=True)
    targets['shuffled'] = np.random.default_rng(64700).permutation(targets['hard'])
    return targets,[mid-start,now()-mid]


def evaluate(cache):
    train,test,_,_,_ = data(cache)
    extra = support(cache,test)
    vocab = sorted({p for r in train for p in r['labels']})
    y = np.array([[int(k in r['labels']) for k in vocab] for r in train])
    start = now()
    x,z,vec = sparse(train,test,True)
    e = vec.transform([r['text'] for r in extra])
    costs = dict(features=now()-start)
    targets,costs['teachers'] = teach(cache,x,e,y)
    gold = np.array([[int(k in r['labels']) for k in vocab] for r in extra])
    targets['projected'] = gold
    assert (gold.sum(axis=1)<=1).all()
    missing = sorted({p for r in test for p in r['labels']}-set(vocab))
    truth = np.array([[p in r['labels'] for p in vocab+missing] for r in test])
    groups = [r['group'] for r in test]
    previous = read(ROOT/'results/r642/report.json')['report']['sparse']['learned']['ids']
    base = np.zeros(truth.shape,bool)
    for i,v in enumerate(previous):
        base[i,v] = True
    start = now()
    joined = vstack([x,e])
    k,l = (joined@joined.T).toarray(),(z@joined.T).toarray()
    stacked = np.hstack([np.vstack([y,t]) for t in targets.values()])
    mid = now()
    result,scored = ridge(k,l,stacked)
    costs['shared'] = [mid-start,scored-mid,now()-scored]
    summary,rows = {},{}
    for name,s in zip(targets,np.hsplit(result,len(targets)),strict=True):
        count = sizes(s)
        pred = np.pad(decode(s,count),((0,0),(0,len(missing))))
        ideal = np.pad(decode(s,truth.sum(axis=1)),((0,0),(0,len(missing))))
        same = (pred==truth).all(axis=1)
        ref = targets[name]
        label = np.where(ref.sum(axis=1)==0,-1,ref.argmax(axis=1))
        correct = (gold.sum(axis=1)>0)&(label==gold.argmax(axis=1))
        summary[name] = dict(hits=int(correct.sum()),exact=int(same.sum()),
                             oracle=int((ideal==truth).all(axis=1).sum()),
                             size=int((count==truth.sum(axis=1)).sum()),micro_f1=2*(pred&truth).sum()/(pred.sum()+truth.sum()))
        rows[name] = dict(labels=label.tolist(),pred=[np.flatnonzero(row).tolist() for row in pred])
        if name=='hard':
            primary = contrast(truth,pred,base,groups)
    lo,hi = primary['interval']
    primary['status'] = 'UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
    assert np.array_equal(np.sort(rows['hard']['labels']),np.sort(rows['shuffled']['labels']))
    return dict(summary=summary,primary=primary,rows=rows),costs


if __name__=='__main__':
    cache,path = map(Path,sys.argv[1:])
    report,costs = evaluate(cache)
    if path.exists():
        assert read(path)['report']==report
    else:
        with path.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    print(report['summary'],report['primary'],costs)
