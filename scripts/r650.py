"""Train-only acceptance rule. Test labels are consulted only in the audit."""
from pathlib import Path
import sys
import json
from time import perf_counter_ns as now
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from r649 import schema,inventory,data
from r639 import load_dense
from r645 import ROOT,read,ridge,sparse,sizes


def baseline(train,test,known):
    x,z,_ = sparse(train,test)
    y = np.array([[int(k in row['labels']) for k in known] for row in train])
    s,_ = ridge((x@x.T).toarray(),(z@x.T).toarray(),y)
    out = [[known[i] for i in np.argsort(-v,kind='stable')[:n]] for v,n in zip(s,sizes(s),strict=True)]
    ref = read(ROOT/'results/r642/report.json')['report']['sparse']['learned']['ids']
    assert [sorted(map(known.index,r)) for r in out]==ref
    return out


def scores(cache,known,novel,props,train,test):
    ids = sorted(props)
    for name,analyzer,grams in [('word','word',(1,2)),('char','char',(3,5))]:
        start = now()
        vec = TfidfVectorizer(analyzer=analyzer,ngram_range=grams)
        x = vec.fit_transform([props[k] for k in ids])
        s = (vec.transform([r['text'] for r in train+test])@x.T).toarray()
        yield name,s,now()-start
    saw = sorted(set(known)&set(props))
    vectors = dict(zip(saw+novel,np.vstack([load_dense(cache,'r650_',len(saw)),
                                           load_dense(cache,'r649_',len(novel))]),strict=True))
    z = np.vstack([load_dense(cache,'train',len(train)),load_dense(cache,'test',len(test))])
    start = now()
    dense = z@np.array([vectors[k] for k in ids]).T
    yield 'dense',dense,now()-start


def threshold(scores,hits):
    order = np.argsort(-scores,kind='stable')
    v = scores[order]
    n = np.arange(1,len(order)+1)
    valid = (n>=20)&(5*np.cumsum(hits[order])>=4*n)&np.r_[v[:-1]!=v[1:],True]
    if not valid.any():
        return None,0,0
    j = np.flatnonzero(valid)[-1]
    return float(v[j]),int(j+1),int(hits[order[:j+1]].sum())


def audit(test,known,novel,base,chosen):
    truth = [set(r['labels']) for r in test]
    initial = [set(row)==g for row,g in zip(base,truth)]
    result = {}
    for name,ids in chosen.items():
        after = []
        accepted = correct = 0
        for row,i,g in zip(base,ids,truth,strict=True):
            answer = row
            if i!=-1:
                accepted += 1
                correct += int(novel[i] in g)
                answer = row[:2]+[novel[i]]
            after.append(set(answer)==g)
        d = np.array(after,int)-np.array(initial,int)
        _,groups = np.unique([r['group'] for r in test],return_inverse=True)
        weights = np.bincount(groups)
        sums = np.bincount(groups,weights=d)
        draw = np.random.default_rng(63704).integers(len(weights),size=(10000,len(weights)))
        lo,hi = np.percentile(sums[draw].sum(axis=1)/weights[draw].sum(axis=1),[2.5,97.5])
        status = 'descriptive' if name!='char' else ('UNCERTAIN' if lo==hi else
                 'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')
        result[name] = dict(accepted=accepted,correct=correct,exact=sum(after),
            gains=int((d==1).sum()),losses=int((d==-1).sum()),delta=d.mean(),interval=[lo,hi],status=status)
    possible = []
    for row,g in zip(base,truth):
        missing = g-set(row)
        possible.append(int(not missing and len(row)==len(g) or
                            len(missing)==1 and missing.issubset(novel) and len(set(row)-g)<=1))
    return result,possible


def run(source,cache,retrieval):
    train,test,_,_,_ = data(cache)
    known,novel,_ = inventory(source,cache)
    props = schema(source)
    ids = sorted(props)
    base = baseline(train,test,known)
    rows = read(retrieval)['report']['rows']
    selected,meta,times = {},{},{}
    index = {k:i for i,k in enumerate(novel)}
    for name,s,ns in scores(cache,known,novel,props,train,test):
        top = s.argmax(axis=1)
        best = s.max(axis=1)
        n = len(train)
        hits = np.array([ids[i] in r['labels'] for i,r in zip(top[:n],train,strict=True)])
        cutoff,count,correct = threshold(best[:n],hits)
        meta[name] = dict(cutoff=cutoff,count=count,correct=correct)
        selected[name] = [index.get(ids[i],-1) if cutoff is not None and v>=cutoff else -1
                          for i,v in zip(top[n:],best[n:],strict=True)]
        selected[name+'_always'] = [r[name]['first'] for r in rows]
        times[name] = ns
    result,possible = audit(test,known,novel,base,selected)
    return dict(summary=result,possible=possible,meta=meta,selected=selected,
                prior=[[known.index(k) for k in r] for r in base]),times


if __name__=='__main__':
    source,cache,retrieval,path = map(Path,sys.argv[1:])
    report,times = run(source,cache,retrieval)
    if path.exists():
        assert read(path)['report']==report
    else:
        with path.open('x') as f:
            print(json.dumps(dict(report=report,ns=times)),file=f)
    print(report['meta'],sum(report['possible']),report['summary'])
