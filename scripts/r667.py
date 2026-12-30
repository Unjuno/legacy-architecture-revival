"""Cross-fit relation matrices independently of held-out memberships."""
import json
from pathlib import Path
import random
import sys
from time import perf_counter_ns as now
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from r661 import pools, load_dense
from r665 import save


def cosine(x):
    norm = np.linalg.norm(x, axis=1, keepdims=True)
    z = x/np.where(norm>0,norm,1)
    g = z@z.T
    np.fill_diagonal(g,0)
    return g


def feature(ids, scores, graph):
    edges = graph[ids[:,:,None],ids[:,None,:]]
    weighted = edges*np.maximum(scores[:,None,:],0)
    return [weighted.sum(2),weighted.max(2)]


def run(cache, private, dense):
    init, _, short, long = pools(cache)
    train = init+short+long
    names = sorted({k for r in train for k in r['labels']})
    y = np.array([[float(k in r['labels']) for k in names] for r in train])
    with np.load(private) as data:
        assert np.array_equal(data['y'],y)
        cross = data['cross']
    ref = json.loads(Path('results/r660/run.json').read_text())['result']['rows']
    s = np.vstack([cross,[v['scores'] for v in ref]])
    ids = np.argsort(-s,axis=1,kind='stable')[:,:16]
    v = np.take_along_axis(s,ids,axis=1)
    ones = np.ones_like(v)
    base = [v,ones*np.arange(16),ones*s.sum(1,keepdims=True),
            np.c_[v[:,0],v[:,:-1]],np.c_[v[:,1:],np.zeros(len(v))],ones*v[:,:1]]
    groups = sorted({r['subject'] for r in train})
    random.Random(66000).shuffle(groups)
    folds = np.array([groups.index(r['subject'])%5 for r in train]+[5]*len(ref))
    if dense:
        a = np.vstack([load_dense(cache,p,len(rows)) for p,rows in
                       [('train',init),('r647_',short),('r661long',long)]]).astype(float)
    result = dict(arms={},graph_ns={},fit_ns={})
    co = []
    target = np.take_along_axis(y,ids[:len(y)],axis=1).ravel()
    for arm in ['none','co']+(['dense','66701','66702','66703'] if dense else []):
        start = now()
        extra = []
        if arm!='none':
            extra = [np.zeros_like(v),np.zeros_like(v)]
            for j in range(6):
                fit = folds[:len(y)]!=j
                test = folds==j
                x = y[fit].T
                if arm!='co':
                    b = a[fit]
                    if arm!='dense':
                        b = np.random.default_rng(int(arm)+10*j).permutation(b)
                    x = x@(b-b.mean(0))
                graph = cosine(x)
                assert np.isfinite(graph).all() and not np.diag(graph).any()
                extra[0][test],extra[1][test] = feature(ids[test],v[test],graph)
        if arm=='co':
            co,extra = extra,[]
        f = np.stack(base+co+extra,axis=2)
        mid = now()
        model = make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000))
        model.fit(f[:len(y)].reshape(-1,f.shape[2]),target)
        assert model[-1].n_iter_[0]<1000
        out = model.decision_function(f[len(y):].reshape(-1,f.shape[2])).reshape(-1,16)
        result['arms'][arm] = [sorted(row[t>0].tolist()) for row,t in zip(ids[len(y):],out)]
        result['graph_ns'][arm] = mid-start
        result['fit_ns'][arm] = now()-mid
    return result


if __name__=='__main__':
    save(Path(sys.argv[3]),run(Path(sys.argv[1]),Path(sys.argv[2]),'--no-dense' not in sys.argv))
