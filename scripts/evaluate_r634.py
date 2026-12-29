"""Replay teacher scores, train sparse controls and enumerate abstract chains."""
import json
from itertools import combinations,product
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.stats import t
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from r634 import select
from evaluate_r632 import calibrator,decode


def evaluate(path,root):
    batches = select(path)
    runs = list(map(json.loads,(root/'scores.jsonl').read_text().splitlines()))
    for batch,r in zip(batches,runs,strict=True):
        assert [a for a,_,_ in batch]==r['ids']
        x = np.array(r['scores'])
        assert x.shape==(len(batch),4) and np.all(x>0) and np.allclose(x.sum(axis=1),1)
    train = [item for b in batches[12:] for item in b]
    y = np.array([v for _,_,v in train])
    prob = np.vstack([r['scores'] for r in runs[12:]])
    costs = dict(fit={},blocks=[])
    start = now()
    frozen = calibrator()
    costs['fit']['frozen'] = now()-start
    start = now()
    head = LogisticRegression(max_iter=1000).fit(np.log(prob),y)
    costs['fit']['head'] = now()-start
    start = now()
    vec = FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2))),
                        ('char',TfidfVectorizer(analyzer='char',ngram_range=(3,5)))])
    X = vec.fit_transform([text for _,text,_ in train])
    costs['fit']['vectorize'] = now()-start
    models = dict(tfidf=LogisticRegression(max_iter=1000),
                  mlp=MLPClassifier(hidden_layer_sizes=(16,),solver='lbfgs',max_iter=500,random_state=63400),
                  student=LogisticRegression(max_iter=1000))
    for k,model in models.items():
        start = now()
        model.fit(X,prob.argmax(axis=1) if k=='student' else y)
        costs['fit'][k] = now()-start
    paths = {n:[np.array(list(product(range(n),repeat=d))) for d in (2,3,4)] for n in (4,6)}
    rows = []
    for i,batch in enumerate(batches[:12]):
        scores = np.array(runs[i]['scores'])
        truth = np.array([v for _,_,v in batch])
        pred,times = {},{}
        for k,model in models.items():
            start = now()
            pred[k] = model.predict(vec.transform([text for _,text,_ in batch]))
            times[k] = now()-start
        start = now()
        pred['head'] = head.predict(np.log(scores))
        times['head'] = now()-start
        times['subset'] = []
        for active in [*combinations(range(3),2),(0,1,2)]:
            mask = np.isin(truth,active)
            gold = truth[mask]
            assert len(gold)==2*len(active)
            arms = {k:v[mask] for k,v in pred.items()}
            elapsed = {}
            for k in ('raw','linear','mandatory','support'):
                start = now()
                arms[k] = decode(k,scores[mask],frozen,active if k=='support' else None)
                elapsed[k] = now()-start
            times['subset'].append(elapsed)
            assert set(arms['mandatory'])==set(range(4)) and set(arms['support'])==set(active)
            result = {}
            for k,v in arms.items():
                errors = v!=gold
                p = 1-errors.mean()
                acc = []
                for d,chains in enumerate(paths[len(gold)],2):
                    wrong = errors[chains].sum(axis=1)
                    value = (1+np.mean(wrong==0)-np.mean(wrong==1)/(3*d))/2
                    assert np.isclose(value,(1+p**d-(1-p)*p**(d-1)/3)/2)
                    acc.append(value)
                result[k] = dict(labels=v.tolist(),correct=int((~errors).sum()),accuracy=np.mean(acc))
            rows.append(dict(seed=63401+i,active=active,gold=gold.tolist(),results=result))
        costs['blocks'].append(times)
    summary = {}
    for n in (2,3):
        group = [r for r in rows if len(r['active'])==n]
        blocks = {}
        for k in models.keys()|{'head','raw','linear','mandatory','support'}:
            blocks[k] = np.array([r['results'][k]['accuracy'] for r in group]).reshape(12,-1).mean(axis=1)
        summary[str(n)] = {k:[v.mean(),sum(r['results'][k]['correct'] for r in group)] for k,v in sorted(blocks.items())}
        if n==2:
            d = blocks['linear']-blocks['tfidf']
            radius = t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
            lo,hi = d.mean()-radius,d.mean()+radius
            summary['primary'] = dict(delta=d.mean(),interval=[lo,hi],status='UNCERTAIN' if radius==0
                                      else 'PASS' if lo>=-.01 else 'FAIL' if hi<-.01 else 'UNCERTAIN')
    return dict(summary=summary,features=X.shape[1],rows=rows),costs


if __name__=='__main__':
    path,root = map(Path,sys.argv[1:])
    report,costs = evaluate(path,root)
    out = root/'report.json'
    if out.exists():
        assert json.loads(out.read_text())['report']==json.loads(json.dumps(report))
    else:
        with out.open('x') as f:
            print(json.dumps(dict(report=report,ns=costs)),file=f)
    print(report['summary'])
