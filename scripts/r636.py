"""Prepare local artifacts and measure one arm per fresh process."""
import json
import os
from pathlib import Path
import random
import resource
import sys
from time import perf_counter_ns as now
import joblib
from r621 import ROOT,teacher,gen

arms = ['embedding','student','tfidf']


def prepare(source,cache,work):
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.pipeline import FeatureUnion
    from sklearn.linear_model import LogisticRegression
    from r634 import select
    batches = select(source)
    data = json.loads(source.read_text())
    def inputs(batch):
        out = []
        for idx,_,_ in batch:
            r,i = idx.split(':')
            v = data[r][int(i)]
            out.append([v['tokens'],v['h'][2][0],v['t'][2][0]])
        return out
    work.mkdir()
    tests = [inputs(b) for b in batches[:12]]
    training = [item for b in batches[12:] for item in b]
    (work/'inputs.json').write_text(json.dumps([inputs(training[:6]),tests]))
    x = np.load(cache)['x'][72:]
    y = [v[2] for v in training]
    net = LogisticRegression(max_iter=1000).fit(x,y)
    joblib.dump((None,net),work/'embedding')
    vec = FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2))),
                        ('char',TfidfVectorizer(analyzer='char',ngram_range=(3,5)))])
    z = vec.fit_transform([v[1] for v in training])
    for name,labels in [('tfidf',y),('student',net.predict(x))]:
        model = LogisticRegression(max_iter=1000).fit(z,labels)
        joblib.dump((vec,model),work/name)


def render(item):
    tokens,a,b = item
    tokens = tokens.copy()
    for span,name in sorted([(a,'Alice'),(b,'Bob')],reverse=True):
        tokens[span[0]:span[-1]+1] = [name]
    return ' '.join(tokens)


def worker(work,model,name,seed):
    warm,batches = json.loads((work/'inputs.json').read_text())
    ref = json.loads((ROOT/'results/r635/report.json').read_text())['report']['rows'][3::4]
    truth = [r['gold'] for r in ref]
    # The caller supplies queries constructed before classification.
    queries = [[(i,tuple(y[(i+j)%6] for j in range(d))) for i in range(6) for d in range(1,5)] for y in truth]
    start = now()
    vec,net = joblib.load(work/name)
    size = (work/name).stat().st_size
    if name=='embedding':
        encode = teacher(model,embeddings=True)
        size += sum(p.stat().st_size for p in model.rglob('*') if p.is_file())
    load = now()-start

    def predict(batch,questions):
        texts = [render(item) for item in batch]
        x = vec.transform(texts) if vec is not None else encode([dict(text=t) for t in texts])
        labels = net.predict(x).tolist()
        edges = {(i,y):(i+1)%6 for i,y in enumerate(labels)}
        answers = []
        for i,seq in questions:
            u = i
            for rel in seq:
                u = edges.get((u,rel))
            answers.append(u==(i+len(seq))%6)
        return labels,answers

    start = now()
    predict(warm,queries[0])
    warm_ns = now()-start
    order = list(range(12))
    random.Random(seed).shuffle(order)
    rows = []
    for i in order:
        start = now()
        labels,answers = predict(batches[i],queries[i])
        elapsed = now()-start
        assert labels==ref[i]['results'][name]['labels']
        assert answers==[all(labels[(j+k)%6]==v for k,v in enumerate(seq)) for j,seq in queries[i]]
        rows.append(dict(i=i,ns=elapsed,answers=answers,labels=labels))
    assert ('onnxruntime' in sys.modules)==(name=='embedding')
    return dict(name=name,seed=seed,load_ns=load,warm_ns=warm_ns,bytes=size,
                rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=rows)


if __name__=='__main__':
    if sys.argv[1]=='prepare':
        prepare(*map(Path,sys.argv[2:]))
    else:
        print(json.dumps(worker(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]))))
