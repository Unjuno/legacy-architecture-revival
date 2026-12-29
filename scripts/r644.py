"""Private dual factorization. Training vectors must stay local."""
from pathlib import Path
import sys
import random
import json
import resource
from time import perf_counter_ns as now
import joblib
import numpy as np


def pack(cache,local):
    from evaluate_r638 import data,sparse
    from scipy.linalg import solve
    start = now()
    train,test,_,_,_ = data(cache)
    vocab = sorted({k for row in train for k in row['labels']})
    targets = np.array([[int(k in row['labels']) for k in vocab] for row in train])
    x,_,vec = sparse(train,test,True)
    k = (x@x.T).toarray()
    m = k.mean(axis=0)
    centered = k-m-m[:,None]+m.mean()
    dual = solve(centered+.1*np.eye(len(train)),targets-targets.mean(axis=0),assume_a='pos')
    dual -= dual.mean(axis=0)
    bias = targets.mean(axis=0)-m@dual
    local.mkdir()
    joblib.dump(vec,local/'vectorizer')
    joblib.dump((x,dual,bias),local/'dual')
    (local/'vocab').write_text(json.dumps(vocab))
    elapsed = now()-start
    (local/'texts').write_text(json.dumps([r['text'] for r in train[:32]+test]))
    return dict(build_ns=elapsed,nnz=x.nnz,shape=x.shape)


def worker(local,seed):
    texts = json.loads((local/'texts').read_text())
    start = now()
    vocab = json.loads((local/'vocab').read_text())
    vec = joblib.load(local/'vectorizer')
    x,dual,bias = joblib.load(local/'dual')
    size = sum((local/name).stat().st_size for name in ('vocab','vectorizer','dual'))
    load = now()-start

    def infer(batch):
        z = (vec.transform(batch)@x.T)@dual+bias
        sizes = np.rint(z.sum(axis=1)).clip(1,3).astype(int)
        return [[vocab[j] for j in sorted(np.argsort(-row,kind='stable')[:n])]
                for row,n in zip(z,sizes,strict=True)]

    start = now()
    infer(texts[:32])
    warm = now()-start
    order = list(range(24))
    random.Random(seed).shuffle(order)
    rows = []
    for i in order:
        batch = texts[32*(1+i):32*(2+i)]
        start = now()
        y = infer(batch)
        elapsed = now()-start
        rows.append(dict(i=i,ns=elapsed,indices=[[vocab.index(k) for k in r] for r in y]))
    assert 'onnxruntime' not in sys.modules
    return dict(arm='dual',seed=seed,load=load,warm=warm,size=size,
                rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=rows)


def audit(source,ref,root):
    def read(p):
        return json.loads(p.read_text())
    expected = read(source/'report.json')['report']['sparse']['learned']['ids']
    stats = {}
    equal = True
    times = []
    for arm,directory in [('sparse',ref),('dual',root)]:
        runs = [read(directory/f'{arm}-{i}.json') for i in range(3)]
        values = []
        for i,r in enumerate(runs):
            order = list(range(24))
            random.Random(64001+i).shuffle(order)
            assert r['arm']==arm and r['seed']==64001+i and [v['i'] for v in r['rows']]==order
            rows = sorted(r['rows'],key=lambda v:v['i'])
            matched = [y for row in rows for y in row['indices']]==expected
            if arm=='sparse':
                assert matched
            equal &= matched
            values.append([v['ns'] for v in rows])
        times.append(np.median(values,axis=0))
        assert len({r['size'] for r in runs})==1
        stats[arm] = dict(size=runs[0]['size'],rss=max(r['rss'] for r in runs),
                          ms=np.percentile(np.array(values)/1e6,[0,50,100]).tolist())
    ratio = stats['dual']['size']/stats['sparse']['size']
    stats.update(equal=equal,fraction=ratio,primal_over_dual=np.mean(times[0]/times[1]),
                 status='PASS' if equal and ratio<=.5 else 'FAIL')
    out = root/'report.json'
    if out.exists():
        assert stats==read(out)
    else:
        with out.open('x') as f:
            print(json.dumps(stats,indent=2),file=f)
    return stats


if __name__=='__main__':
    if sys.argv[1]=='pack':
        result = pack(*map(Path,sys.argv[2:]))
    elif sys.argv[1]=='audit':
        result = audit(*map(Path,sys.argv[2:]))
    else:
        result = worker(Path(sys.argv[1]),int(sys.argv[2]))
    print(json.dumps(result))
