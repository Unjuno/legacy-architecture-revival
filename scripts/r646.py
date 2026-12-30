"""Factorial ranking and set-size interventions using training sources only."""
import sys
from pathlib import Path
import json
import numpy as np
from scipy.sparse import vstack
from time import perf_counter_ns as now
from r645 import data,support,records,sparse,ridge,read,ROOT,contrast,sizes,append,decode


def pools(cache):
    train,test,_,_,_ = data(cache)
    short = support(cache,test)
    held = {k for r in test for k in r['triples']}
    subjects = {r['subject'] for r in test}
    seen = {r['norm'] for r in test+train+short}
    long = []
    for r in records(cache,'R646_sources.json'):
        if r['subject'] in subjects or r['norm'] in seen or not held.isdisjoint(r['triples']):
            continue
        seen.add(r['norm'])
        long.append(r)
    assert long
    return train,test,short,long


def score_banks(cache):
    train,test,short,long = pools(cache)
    base_ids = sorted({k for r in train for k in r['labels']})
    vocab = sorted({k for r in train+short+long for k in r['labels']})
    start = now()
    x,z,vec = sparse(train,test,True)
    add = vec.transform([r['text'] for r in short+long])
    x = vstack([x,add])
    mid = now()
    k,l = (x@x.T).toarray(),(z@x.T).toarray()
    y = np.array([[int(v in r['labels']) for v in vocab] for r in train+short+long])
    costs = dict(features=mid-start,grams=now()-mid)
    n,m = len(train),len(train)+len(short)
    all_scores = {}
    for name,idx in [('base',np.arange(n)),('short',np.arange(m)),('long',np.r_[0:n,m:len(y)]),
                     ('both',np.arange(len(y)))]:
        start = now()
        a,b = k[np.ix_(idx,idx)],l[:,idx]
        pred,_ = ridge(a,b,y[idx])
        costs[name] = now()-start
        if name!='base':
            ref,_ = append(a,b,y[idx],n)
            assert np.allclose(ref,pred,atol=1e-9,rtol=0)
        pred[:,~y[idx].any(axis=0)] = -np.inf
        all_scores[name] = pred
    return all_scores,test,short,long,vocab,base_ids,costs


def study(cache):
    scores,test,short,long,vocab,base,costs = score_banks(cache)
    unknown = sorted({k for r in test for k in r['labels']}-set(vocab))
    truth = np.array([[v in r['labels'] for v in vocab+unknown] for r in test])
    novel = np.array([not set(r['labels']).issubset(base) for r in test])
    sizes_by = {k:sizes(np.where(np.isfinite(v),v,0)) for k,v in scores.items()}
    sizes_by.update(two=np.full(len(test),2),oracle=truth.sum(axis=1))
    assert max(sizes_by['oracle'])<=3
    results = {}
    primary = {}
    saved = {}
    for name,s in scores.items():
        possible = np.pad(np.isfinite(s[0]),(0,len(unknown)))
        results[name] = dict(classes=int(possible.sum()),ceiling=int((~truth[:,~possible].any(axis=1)).sum()),
                             mean_size=sizes_by[name].mean())
        rank = np.argsort(-s,axis=1,kind='stable')
        saved[name] = dict(top=rank[:,:3].tolist(),size=sizes_by[name].tolist())
        for mode,c in sizes_by.items():
            p = np.pad(decode(s,c),((0,0),(0,len(unknown))))
            ok = (p==truth).all(axis=1)
            results[name][mode] = [int(ok.sum()),int(ok[novel].sum()),2*(p&truth).sum()/(p.sum()+truth.sum())]
            if mode==name:
                primary[name] = p
    old = read(ROOT/'results/r645/report.json')['report']
    for arm,key in [('short','expanded'),('base','base')]:
        prior_vocab = sorted(set(base)|{k for r in short for k in r['labels']})
        assert [sorted(vocab.index(prior_vocab[j]) for j in v) for v in old['outputs'][key]]==[
            np.flatnonzero(r).tolist() for r in primary[arm]]
    r = contrast(truth,primary['both'],primary['short'],[r['group'] for r in test])
    lo,hi = r['interval']
    r['status'] = 'UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
    return dict(summary=results,primary=r,long_ids=[r['id'] for r in long],banks=saved,
                gold=[np.flatnonzero(r).tolist() for r in truth]),costs


if __name__=='__main__':
    cache,path = map(Path,sys.argv[1:])
    report,costs = study(cache)
    if path.exists():
        assert read(path)['report']==report
    else:
        with path.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    print(len(report['long_ids']),report['primary'],costs)
    for name,row in report['summary'].items():
        print(name,{k:v[:2] if isinstance(v,list) else v for k,v in row.items()})
