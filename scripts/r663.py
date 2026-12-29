"""Compare sparse and fused additive programs on the same dev texts."""
import json
from pathlib import Path
import random
import resource
import sys
from time import perf_counter_ns as now
import joblib
import numpy as np
from r621 import teacher


def worker(local,model,arm,seed):
    texts = json.loads((local/'texts').read_text())
    start = now()
    vocab = json.loads((local/'vocab').read_text())
    vec = joblib.load(local/'vec')
    head = joblib.load(local/(arm+'.head'))
    with np.load(local/(arm+'.npz')) as archive:
        w,wd,bias = [archive[k] for k in ('w','wd','bias')]
    size = sum((local/k).stat().st_size for k in ['vocab','vec',arm+'.npz',arm+'.head'])
    if arm=='fusion':
        encode = teacher(model,embeddings=True)
        size += sum(p.stat().st_size for p in model.rglob('*') if p.is_file())
    load = now()-start

    def infer(batch):
        s = vec.transform(batch)@w+bias
        if arm=='fusion':
            s += encode([dict(text=t) for t in batch])@wd
        count = head.predict(np.c_[s.sum(axis=1),-np.sort(-s)[:,:5]])
        order = np.argsort(-s,axis=1,kind='stable')
        return [[vocab[j] for j in row[:n]] for row,n in zip(order,count)]

    start = now()
    infer(texts[:32])
    warm = now()-start
    rows = []
    order = list(range(17))
    random.Random(seed).shuffle(order)
    for i in order:
        batch = texts[32+i*32:64+i*32]
        start = now()
        out = infer(batch)
        elapsed = now()-start
        rows.append(dict(i=i,ns=elapsed,ids=[sorted(vocab.index(k) for k in row) for row in out]))
    assert ('onnxruntime' in sys.modules)==(arm=='fusion')
    return dict(seed=seed,arm=arm,load=load,warm=warm,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                size=size,rows=rows)


if __name__=='__main__':
    print(json.dumps(worker(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]))))
