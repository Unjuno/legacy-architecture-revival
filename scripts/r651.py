"""Learn candidate acceptance on training predicates masked in turn."""
from pathlib import Path
from time import perf_counter_ns as now
import sys
import json
import random
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from r650 import inventory,data,schema,read,ROOT,scores


def features(matrices,indices,count,depth=1):
    # Input columns are in alphabetical order.
    winners,first,second = [],[],[]
    for matrix in matrices:
        z = matrix[indices].copy() if isinstance(indices,slice) else matrix[indices]
        allowed = count
        z[:,~allowed] = -np.inf
        top = z.argmax(axis=1)
        rows = np.arange(len(z))
        first.append(z[rows,top])
        z[rows,top] = -np.inf
        second.append(z.max(axis=1))
        winners.append(top)
        if depth>1:
            if len(winners)==1:
                additional = []
            for _ in range(depth-1):
                nxt = z.argmax(axis=1)
                additional.append(nxt)
                z[rows,nxt] = -np.inf
    w = np.sort(np.column_stack(winners+(additional if depth>1 else [])),axis=1)
    i,j = np.nonzero(np.c_[np.ones(len(w),bool),np.diff(w,axis=1)!=0])
    ids = w[i,j]
    x = []
    for z,top,a,b in zip(matrices,winners,first,second):
        s = z[indices][i,ids]
        win = ids==top[i]
        x.extend([s,s-np.where(win,b[i],a[i]),win])
    return i,ids,np.column_stack(x)


def fit(matrices,n,mask,aligned,targets,seed,depth=1):
    order = aligned.copy()
    random.Random(seed).shuffle(order)
    xx,yy = [],[]
    for fold in range(5):
        allowed = mask.copy()
        allowed[order[fold::5]] = True
        i,ids,x = features(matrices,slice(0,n),allowed,depth)
        xx.append(x)
        yy.extend(k in targets[t] for t,k in zip(i,ids,strict=True))
    net = make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000))
    net.fit(np.vstack(xx),yy)
    return net,len(yy),sum(yy)


def choose(net,rows,candidates,x,n):
    p = net.predict_proba(x)[:,1]
    best = np.full(n,-1)
    vals = np.zeros(n)
    for i,k,v in zip(rows,candidates,p,strict=True):
        if v>vals[i]:
            vals[i] = v
            best[i] = k
    best[vals<.5] = -1
    return best.tolist(),vals.tolist()


def compare(d,groups):
    _,idx = np.unique(groups,return_inverse=True)
    totals = np.bincount(idx,weights=np.mean(d,axis=0))
    sizes = np.bincount(idx)
    draw = np.random.default_rng(63704).integers(len(sizes),size=(10000,len(sizes)))
    lo,hi = np.percentile(totals[draw].sum(axis=1)/sizes[draw].sum(axis=1),[2.5,97.5])
    return dict(delta=np.mean(d),interval=[lo,hi],status='UNCERTAIN' if lo==hi else
                'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')


def study(source,cache):
    known,novel,_ = inventory(source,cache)
    train,test,_,_,_ = data(cache)
    props = schema(source)
    ids = sorted(props)
    index = {k:i for i,k in enumerate(ids)}
    mask = np.array([k not in known for k in ids])
    aligned = np.flatnonzero(~mask).tolist()
    assert len(aligned)==123 and [k for k in ids if k not in known]==novel
    targets = [{index[k] for k in r['labels'] if k in index} for r in train]
    prior = read(ROOT/'results/r650/report.json')['report']['prior']
    base = [[known[j] for j in v] for v in prior]
    matrices = [v for _,v,_ in scores(cache,known,novel,props,train,test)]
    result,costs = {},{}
    for name,mats in [('lexical',matrices[:2]),('combined',matrices)]:
        n = len(train)
        i,c,x = features(mats,slice(n,None),mask)
        unions = [[] for _ in test]
        for t,k in zip(i,c):
            unions[t].append(int(k))
        runs,elapsed = [],[]
        for seed in range(65101,65106):
            start = now()
            net,examples,positive = fit(mats,n,mask,aligned,targets,seed)
            mid = now()
            best,p = choose(net,i,c,x,len(test))
            elapsed.append([mid-start,now()-mid])
            runs.append(dict(seed=seed,examples=examples,positive=positive,best=best,p=p))
        gold = [set(r['labels']) for r in test]
        before = np.array([set(r)==g for r,g in zip(base,gold)],int)
        assert before.sum()==267
        def edited(row,k):
            return set(row[:2]+[ids[k]]) if k>=0 else set(row)
        upper = sum(int(hit or any(edited(v,k)==g for k in candidates))
                    for hit,v,g,candidates in zip(before,base,gold,unions,strict=True))
        inclusion = sum(sum(ids[k] in g for k in u) for g,u in zip(gold,unions))
        changes = []
        for r in runs:
            accepted = [(k,g) for k,g in zip(r['best'],gold) if k>=0]
            assert all(mask[k] for k,g in accepted)
            after = np.array([edited(v,k)==g for v,k,g in zip(base,r['best'],gold,strict=True)],int)
            d = after-before
            changes.append(d)
            r['metrics'] = [len(accepted),sum(ids[k] in g for k,g in accepted),int(after.sum()),
                            int((d==1).sum()),int((d==-1).sum())]
        summary = compare(changes,[r['group'] for r in test])
        if name=='lexical':
            summary['status']='descriptive'
        result[name] = dict(summary=summary,upper=upper,inclusion=inclusion,unions=unions,runs=runs)
        costs[name] = elapsed
    return result,costs


if __name__=='__main__':
    source,cache,path = map(Path,sys.argv[1:])
    report,costs = study(source,cache)
    if path.exists():
        assert read(path)['report']==report
    else:
        with path.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    for k,r in report.items():
        print(k,r['summary'],r['upper'],r['inclusion'],[row['metrics'] for row in r['runs']])
