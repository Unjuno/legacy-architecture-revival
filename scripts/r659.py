"""Compare sparse and fused additive programs on the same dev texts."""
import json
from pathlib import Path
import random
import resource
import sys
from time import perf_counter_ns as now
import joblib
import numpy as np
from r621 import ROOT,teacher


def pack(cache,local):
    from r657 import geometry,fit,ridge,sparse
    from r637 import records
    from r639 import data,load_dense
    train,test,_,_,_ = data(cache)
    dev = records(cache,'R658_sources.json')
    ref = json.loads((ROOT/'results/r658/report.json').read_text())
    assert [r['id'] for r in dev]==ref['ids']
    vocab = json.loads((local/'vocab').read_text())
    y = np.array([[int(k in r['labels']) for k in vocab] for r in train])
    groups = sorted({r['group'] for r in train})
    random.Random(65400).shuffle(groups)
    folds = np.array([groups.index(r['group'])%5 for r in train])
    x,_,_ = sparse(train,test)
    k = (x@x.T).toarray()
    info = {}
    for arm in ['sparse','fusion']:
        start = now()
        if arm=='fusion':
            a = load_dense(cache,'train',len(train))
            k += 2*a@a.T
        cross = np.zeros(y.shape,float)
        for j in range(5):
            m = folds==j
            cross[m],_ = ridge(k[~m][:,~m],k[m][:,~m],y[~m])
        ids,features = geometry(cross)
        hits = np.take_along_axis(y,ids,axis=1)
        valid = hits.sum(axis=1)==y.sum(axis=1)
        model = fit(features[valid],hits[valid],y.sum(axis=1)[valid])
        joblib.dump(model,local/(arm+'.head'))
        info[arm] = dict(eligible=int(valid.sum()),ns=now()-start)
    (local/'dev659').write_text(json.dumps([r['text'] for r in train[:16]+dev]))
    return info


def worker(local,model,arm,seed):
    texts = json.loads((local/'dev659').read_text())
    start = now()
    vocab = json.loads((local/'vocab').read_text())
    vec = joblib.load(local/'vectorizer')
    scaler,nets,count = joblib.load(local/(arm+'.head'))
    with np.load(local/(arm+'.npz')) as archive:
        w,wd,bias = [archive[k] for k in ('w','wd','bias')]
    size = sum((local/k).stat().st_size for k in ['vocab','vectorizer',arm+'.npz',arm+'.head'])
    if arm=='fusion':
        encode = teacher(model,embeddings=True)
        size += sum(p.stat().st_size for p in model.rglob('*') if p.is_file())
    load = now()-start

    def infer(batch):
        s = vec.transform(batch)@w+bias
        if arm=='fusion':
            s += encode([dict(text=t) for t in batch])@wd
        bank = np.argsort(-s,axis=1,kind='stable')[:,:5]
        f = scaler.transform(np.c_[s.sum(axis=1),np.take_along_axis(s,bank,axis=1)])
        wts = np.column_stack([net.decision_function(f) for net in nets])
        extra = count.predict_log_proba(f)
        order = np.argsort(-wts,axis=1,kind='stable')[:,:3]
        n = (np.take_along_axis(wts,order,axis=1).cumsum(axis=1)+extra).argmax(axis=1)+1
        outputs = [[vocab[j] for j in row[o[:h]]] for row,o,h in zip(bank,order,n)]
        return outputs,bank,s.sum(axis=1),extra.argmax(axis=1)+1

    start = now()
    infer(texts[:16])
    warm = now()-start
    rows = []
    order = list(range(21))
    random.Random(seed).shuffle(order)
    for i in order:
        batch = texts[16+i*16:32+i*16]
        start = now()
        out,bank,sums,count_only = infer(batch)
        elapsed = now()-start
        rows.append(dict(i=i,ns=elapsed,ids=[sorted(vocab.index(k) for k in row) for row in out],
                    base=[sorted(r[:n].tolist()) for r,n in zip(bank,np.rint(sums).clip(1,3).astype(int))],
                    size=[sorted(r[:n].tolist()) for r,n in zip(bank,count_only)]))
    assert ('onnxruntime' in sys.modules)==(arm=='fusion')
    return dict(seed=seed,arm=arm,load=load,warm=warm,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                size=size,rows=rows)


if __name__=='__main__':
    if sys.argv[1]=='pack':
        result = pack(*map(Path,sys.argv[2:]))
    else:
        result = worker(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]))
    print(json.dumps(result))
