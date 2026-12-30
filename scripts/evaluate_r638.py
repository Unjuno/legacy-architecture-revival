"""R638 common feature pipeline and train-only fitting."""
from collections import Counter
import json
from pathlib import Path
import sys
from time import perf_counter_ns as now
import numpy as np
from scipy.linalg import solve
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.neural_network import MLPClassifier
from r637 import records,split


def data(cache):
    train,test,_ = split(records(cache),True)
    counts = Counter(k for r in train for k in r['labels'])
    vocab = sorted(counts,key=lambda k:(-counts[k],k))[:16]
    def targets(rows):
        return np.array([[int(k in r['labels']) for k in vocab] for r in rows])
    return train,test,vocab,targets(train),targets(test)


def sparse(train,test,return_vectorizer=False):
    start = now()
    vec = FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2))),
                        ('char',TfidfVectorizer(analyzer='char',ngram_range=(3,5)))])
    x = vec.fit_transform([r['text'] for r in train])
    mid = now()
    z = vec.transform([r['text'] for r in test])
    return x,z,vec if return_vectorizer else [mid-start,now()-mid]


def save(root,name,prob,**meta):
    assert prob.shape==(768,16) and np.isfinite(prob).all()
    with (root/(name+'.json')).open('x') as f:
        print(json.dumps(dict(pred=(prob>=.5).astype(int).tolist(),**meta)),file=f)


def mlps(cache,root):
    train,test,vocab,y,t = data(cache)
    x,z,vec_ns = sparse(train,test)
    for seed in range(63701,63704):
        start = now()
        net = MLPClassifier(hidden_layer_sizes=(32,),solver='adam',max_iter=50,batch_size=128,
                            n_iter_no_change=51,random_state=seed)
        net.fit(x,y)
        mid = now()
        prob = net.predict_proba(z)
        elapsed = now()-mid
        assert net.n_iter_==50
        save(root,'mlp'+str(seed),prob,seed=seed,ns=[mid-start,elapsed],vec_ns=vec_ns)


def ridge(k,l,y):
    # Center training and evaluation features on the training mean.
    m = k.mean(axis=0)
    kc = k-m-m[:,None]+m.mean()
    coef = solve(kc+.1*np.eye(len(k)),y-y.mean(axis=0),assume_a='pos')
    mid = now()
    scores = (l-m-l.mean(axis=1,keepdims=True)+m.mean())@coef+y.mean(axis=0)
    return scores,mid


def compare(cache,root):
    train,test,vocab,y,t = data(cache)
    x,z,vec_ns = sparse(train,test)
    entries = iter(map(json.loads,(root/'batches.jsonl').read_text().splitlines()))
    def dense(rows,part):
        arrays = []
        for i in range(0,len(rows),32):
            b = next(entries)
            assert (b['split'],b['i'],b['ids'])==(part,i,[r['id'] for r in rows[i:i+32]])
            arrays.append(np.load(cache/f'{part}{i}.npy'))
        return np.vstack(arrays).astype(float)
    a,b = dense(train,'train'),dense(test,'test')
    assert next(entries,None) is None
    assert np.allclose(np.linalg.norm(np.vstack([a,b]),axis=1),1)
    start = now()
    ks = (x@x.T).toarray()
    mid = now()
    ls = (z@x.T).toarray()
    end = now()
    kd = a@a.T
    end2 = now()
    ld = b@a.T
    gram_ns = [mid-start,end-mid,end2-end,now()-end2]
    for name in ('sparse','dense','fusion'):
        start = now()
        k,l = {'sparse':(ks,ls),'dense':(kd,ld)}.get(name,(None,None))
        if name=='fusion':
            k,l = ks+2*kd,ls+2*ld
        score,mid = ridge(k,l,y)
        save(root,name,score,ns=[mid-start,now()-mid])
    info = dict(features=x.shape[1],vec_ns=vec_ns,gram_ns=gram_ns,vocab=vocab,
                train=y.tolist(),truth=t.tolist(),groups=[r['group'] for r in test])
    with (root/'targets.json').open('x') as f:
        print(json.dumps(info),file=f)


if __name__=='__main__':
    {'mlp':mlps,'ridge':compare}[sys.argv[1]](*map(Path,sys.argv[2:]))
