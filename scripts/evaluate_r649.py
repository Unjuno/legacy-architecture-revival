"""Exact spelling defines eligibility. Top suggestions do not imply acceptance."""
from pathlib import Path
import json
import sys
from time import perf_counter_ns as now
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from r649 import inventory,data,schema
from r639 import load_dense
from r621 import ROOT


def channels(cache,desc,test):
    for name,analyzer,grams in [('word','word',(1,2)),('char','char',(3,5))]:
        start = now()
        vec = TfidfVectorizer(analyzer=analyzer,ngram_range=grams)
        doc = vec.fit_transform(desc)
        mid = now()
        sim = (vec.transform([r['text'] for r in test])@doc.T).toarray()
        yield name,sim,[mid-start,now()-mid]
    doc = load_dense(cache,'r649_',len(desc))
    x = load_dense(cache,'test',len(test))
    assert all(np.allclose(np.linalg.norm(z,axis=1),1) for z in (doc,x))
    start = now()
    dense = x@doc.T
    yield 'dense',dense,[0,now()-start]


def context(source,cache):
    known,novel,desc = inventory(source,cache)
    train,test,_,_,_ = data(cache)
    new = [sorted(set(r['labels'])-set(known)) for r in test]
    unknown = sorted(set().union(*new))
    assert len(known)==190 and len(unknown)==31 and sum(map(bool,new))==78
    ref = json.loads((ROOT/'results/r642/report.json').read_text())['report']
    assert [[(known+unknown)[i] for i in row] for row in ref['gold']]==[
        sorted(r['labels'],key=(known+unknown).index) for r in test]
    return known,novel,desc,test,new


def evaluate(source,cache):
    known,novel,desc,test,new = context(source,cache)
    index = {k:i for i,k in enumerate(novel)}
    covered = [all(k in index for k in row) for row in new]
    total = sum(map(len,new))
    found = sum(k in index for row in new for k in row)
    summary = dict(properties=len(schema(source)),candidates=len(novel),ceiling=sum(covered),
                   status='PASS' if sum(covered)>=.9*len(test) else 'FAIL',
                   new_types=len(set().union(*new)&set(novel)),occurrences=total,reachable=found)
    rows = [dict(reachable=[index[k] for k in row if k in index],missing=sum(k not in index for k in row))
            for row in new]
    times = {}
    for name,scores,cost in channels(cache,desc,test):
        start = now()
        order = np.argsort(-scores,axis=1,kind='stable')
        times[name] = cost+[now()-start]
        for r,v,o in zip(rows,scores,order,strict=True):
            ranks = [int(np.where(o==i)[0][0]+1) for i in r['reachable']]
            r[name] = dict(first=int(o[0]),s=float(v[o[0]]),ranks=ranks)
        summary[name] = {}
        for k in (1,5,20,100):
            hits = sum(rank<=k for row in rows for rank in row[name]['ranks'])
            summary[name][str(k)] = dict(hits=hits,recall=hits/total,conditional=hits/found if found else None,
                                         known_false_suggestions=690*k)
    return dict(summary=summary,rows=rows),times


if __name__=='__main__':
    source,cache,out = map(Path,sys.argv[1:])
    report,times = evaluate(source,cache)
    if out.exists():
        assert json.loads(out.read_text())['report']==report
    else:
        with out.open('x') as f:
            print(json.dumps(dict(report=report,ns=times)),file=f)
    print(report['summary'])
