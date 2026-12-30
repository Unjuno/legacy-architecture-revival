"""Offline packaging and isolated text-to-predicate inference."""
import json
from pathlib import Path
import random
import resource
import sys
from time import perf_counter_ns as now
import joblib
import numpy as np
from r621 import teacher


def pack(cache,local):
    from evaluate_r638 import data
    train,test,vocab,_,_ = data(cache)
    (local/'vocab').write_text(json.dumps(vocab))
    (local/'texts').write_text(json.dumps([r['text'] for r in train[:32]+test]))


def worker(local,model,arm,seed,cardinality=False):
    texts = json.loads((local/'texts').read_text())
    start = now()
    vocab = json.loads((local/'vocab').read_text())
    vec = joblib.load(local/'vectorizer')
    size = sum((local/name).stat().st_size for name in ['vocab','vectorizer',arm+'.npz'])
    with np.load(local/(arm+'.npz')) as archive:
        w,wd,bias = [archive[k] for k in ('w','wd','bias')]
    if arm=='fusion':
        encode = teacher(model,embeddings=True)
        size += sum(p.stat().st_size for p in model.rglob('*') if p.is_file())
    load = now()-start

    def infer(batch):
        z = vec.transform(batch)@w+bias
        if arm=='fusion':
            z += encode([dict(text=s) for s in batch])@wd
        if cardinality:
            sizes = np.rint(z.sum(axis=1)).clip(1,3).astype(int)
            return [[vocab[j] for j in sorted(np.argsort(-row,kind='stable')[:n])]
                    for row,n in zip(z,sizes,strict=True)]
        return [[vocab[j] for j in np.flatnonzero(row>=.5)] for row in z]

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
    assert ('onnxruntime' in sys.modules)==(arm=='fusion')
    return dict(arm=arm,seed=seed,load=load,warm=warm,size=size,
                rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rows=rows)


if __name__=='__main__':
    if sys.argv[1]=='pack':
        pack(*map(Path,sys.argv[2:]))
    else:
        print(json.dumps(worker(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]))))
