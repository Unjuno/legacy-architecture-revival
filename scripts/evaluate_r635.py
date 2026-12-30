"""Score frozen embeddings and sparse hard-label transfer on the same FewRel split."""
from pathlib import Path
import sys
import json
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from r634 import select
from r621 import ROOT


def study(source,cache):
    batches = select(source)
    archive = json.loads((ROOT/'results/r634/report.json').read_text())['report']['rows']
    data = np.load(cache)
    x = data['x']
    assert x.shape[0]==216
    train = [v for b in batches[12:] for v in b]
    start = now()
    net = LogisticRegression(max_iter=1000).fit(x[72:],[v[2] for v in train])
    mid = now()
    labels = net.predict(x[72:])
    costs = dict(load=int(data['load']),encoding=data['ns'].tolist(),fit=mid-start,label=now()-mid,blocks=[])
    start = now()
    vec = FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2))),
                        ('char',TfidfVectorizer(analyzer='char',ngram_range=(3,5)))])
    z = vec.fit_transform([v[1] for v in train])
    mid = now()
    sparse = LogisticRegression(max_iter=1000).fit(z,labels)
    costs.update(vectorize=mid-start,student=now()-mid)
    rows = []
    for i,b in enumerate(batches[:12]):
        start = now()
        teacher_y = net.predict(x[i*6:i*6+6])
        mid = now()
        student_y = sparse.predict(vec.transform([v[1] for v in b]))
        costs['blocks'].append([mid-start,now()-mid])
        truth = np.array([v[2] for v in b])
        for row in archive[i*4:i*4+4]:
            m = np.isin(truth,row['active'])
            assert truth[m].tolist()==row['gold']
            results = {k:row['results'][k] for k in ('head','tfidf')}
            for name,y in [('embedding',teacher_y),('student',student_y)]:
                correct = int((truth[m]==y[m]).sum())
                p = correct/m.sum()
                acc = np.mean([(1+p**d-(1-p)*p**(d-1)/3)/2 for d in (2,3,4)])
                results[name] = dict(labels=y[m].tolist(),accuracy=acc,correct=correct)
            rows.append(dict(seed=row['seed'],gold=row['gold'],results=results))
    summary = {}
    for n in (2,3):
        group = [r for r in rows if len(r['gold'])==n*2]
        values = {k:np.array([r['results'][k]['accuracy'] for r in group]).reshape(12,-1).mean(axis=1)
                  for k in results}
        summary[str(n)] = {k:[v.mean(),sum(r['results'][k]['correct'] for r in group)] for k,v in values.items()}
        if n==2:
            d = values['embedding']-values['head']
            radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
            lo,hi = d.mean()-radius,d.mean()+radius
            summary['primary'] = dict(delta=d.mean(),interval=[lo,hi],status='UNCERTAIN' if radius==0
                                      else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN')
    return dict(rows=rows,summary=summary,train_labels=labels.tolist(),dimensions=x.shape[1]),costs


if __name__=='__main__':
    source,cache,out = map(Path,sys.argv[1:])
    report,costs = study(source,cache)
    if out.exists():
        assert json.loads(out.read_text())['report']==report
    else:
        with out.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    print(report['summary'])
