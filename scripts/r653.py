"""Resolve the entire predicate set after retrieving several ontology candidates."""
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from r651 import features,fit,compare,inventory,data,schema,scores,read,ROOT
from r645 import sizes,sparse,ridge


def run(source,cache):
    known,novel,_ = inventory(source,cache)
    props = schema(source)
    ids = sorted(props)
    index = {k:i for i,k in enumerate(ids)}
    mask = np.array([k not in known for k in ids])
    aligned = np.flatnonzero(~mask).tolist()
    train,test,_,_,_ = data(cache)
    targets = [{index[k] for k in r['labels'] if k in index} for r in train]
    n = len(train)
    x,z,_ = sparse(train,test)
    labels = np.array([[int(k in row['labels']) for k in known] for row in train])
    prior,_ = ridge((x@x.T).toarray(),(z@x.T).toarray(),labels)
    prior_size = sizes(prior)
    base = read(ROOT/'results/r642/report.json')['report']['sparse']['learned']['ids']
    assert [sorted(np.argsort(-s,kind='stable')[:h]) for s,h in zip(prior,prior_size)]==base
    truth = [set(r['labels']) for r in test]
    old = set(known)
    hits = np.array([{known[j] for j in row}==g for row,g in zip(base,truth)],int)
    mats = [v for _,v,_ in scores(cache,known,novel,props,train,test)]
    costs,report = {},{}
    for channel,m in [('lexical',mats[:2]),('combined',mats)]:
        i,c,feat = features(m,slice(n,None),mask,5)
        assert mask[c].all()
        runs,times = [],[]
        changes = []
        for seed in range(65101,65106):
            start = now()
            net,samples,positive = fit(m,n,mask,aligned,targets,seed,5)
            mid = now()
            prob = net.predict_proba(feat)[:,1]
            bank = np.full((len(test),len(ids)),-np.inf)
            bank[i,c] = prob
            pooled = np.c_[prior,bank]
            top = np.argsort(-pooled,axis=1,kind='stable')[:,:3]
            expanded = sizes(prior.sum(axis=1,keepdims=True)+np.bincount(i,weights=prob)[:,None])
            times.append([mid-start,now()-mid])
            summary = dict(seed=seed,samples=samples,positive=positive,top=top.tolist(),expanded=expanded.tolist())
            vocab = known+ids
            for mode,count in [('fixed',prior_size),('sum',expanded),('oracle',list(map(len,truth)))]:
                pred = [{vocab[j] for j in row[:h]} for row,h in zip(top,count,strict=True)]
                ok = np.array([a==b for a,b in zip(pred,truth)],int)
                delta = ok-hits
                if mode=='fixed':
                    changes.append(delta)
                correct = sum(len(a&b) for a,b in zip(pred,truth))
                summary[mode] = dict(exact=int(ok.sum()),gains=int((delta==1).sum()),losses=int((delta==-1).sum()),
                    f1=2*correct/(sum(map(len,pred))+sum(map(len,truth))),
                    emitted=sum(len(a-old) for a in pred),novel_correct=sum(len((a-old)&b) for a,b in zip(pred,truth)))
            runs.append(summary)
        contrast = compare(changes,[r['group'] for r in test])
        if channel=='lexical':
            contrast['status']='descriptive'
        report[channel] = dict(runs=runs,contrast=contrast)
        costs[channel] = times
    return report,costs


if __name__=='__main__':
    source,cache,path = map(Path,sys.argv[1:])
    report,costs = run(source,cache)
    if path.exists():
        assert read(path)['report']==report
    else:
        with path.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    for k,r in report.items():
        print(k,r['contrast'])
        for mode in ('fixed','sum','oracle'):
            print(mode,{key:np.mean([v[mode][key] for v in r['runs']]).item() for key in r['runs'][0][mode]})
