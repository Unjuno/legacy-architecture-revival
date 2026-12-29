"""Compile all training predicates. No separate coefficients for the count."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.linalg import solve
import joblib
from r639 import data,sparse,load_dense
from r640 import worker
from r621 import ROOT


def pack(cache,local):
    train,test,_,_,_ = data(cache)
    vocab = sorted({k for row in train for k in row['labels']})
    targets = np.array([[int(k in r['labels']) for k in vocab] for r in train])
    ref = json.loads((ROOT/'results/r642/report.json').read_text())['report']
    x,z,vec = sparse(train,test,True)
    a,b = load_dense(cache,'train',len(train)),load_dense(cache,'test',len(test))
    local.mkdir()
    joblib.dump(vec,local/'vectorizer')
    (local/'vocab').write_text(json.dumps(vocab))
    (local/'texts').write_text(json.dumps([r['text'] for r in train[:32]+test]))
    k = (x@x.T).toarray()
    for name in ('sparse','fusion'):
        if name=='fusion':
            k += 2*a@a.T
        m = k.mean(axis=0)
        centered = k-m-m[:,None]+m.mean()
        dual = solve(centered+.1*np.eye(len(train)),targets-targets.mean(axis=0),assume_a='pos')
        dual -= dual.mean(axis=0)
        bias = targets.mean(axis=0)-m@dual
        w = x.T@dual
        wd = 2*a.T@dual if name=='fusion' else np.empty((0,len(vocab)))
        score = z@w+bias
        if name=='fusion':
            score += b@wd
        sizes = np.rint(score.sum(axis=1)).clip(1,3).astype(int)
        assert [sorted(np.argsort(-row,kind='stable')[:n]) for row,n in zip(score,sizes)]==ref[name]['learned']['ids']
        np.savez(local/(name+'.npz'),w=w,wd=wd,bias=bias)


if __name__=='__main__':
    if sys.argv[1]=='pack':
        pack(*map(Path,sys.argv[2:]))
    else:
        print(json.dumps(worker(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],int(sys.argv[4]),True)))
